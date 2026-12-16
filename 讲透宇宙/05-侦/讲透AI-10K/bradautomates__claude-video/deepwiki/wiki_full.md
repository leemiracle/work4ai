# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)

</details>



The `claude-video` project (commonly referred to by its primary command, `/watch`) provides Claude with the ability to "see" and "hear" video content. While Claude natively handles text and static images, this tool bridges the gap by downloading video content, extracting frames as visual snapshots, and generating timestamped transcripts.

The system is designed to be a lightweight, "zero-config" utility that integrates into various Claude surfaces, including **Claude Code**, the **claude.ai** web interface (via Skills), and **Agent Skills** hosts like **Codex** or **Cursor**. It leverages industry-standard tools like `yt-dlp` for media acquisition, `ffmpeg` for frame extraction, and Whisper (via Groq or OpenAI) for audio transcription.

### System Capabilities and Rationale

The primary goal of `/watch` is to ground Claude's responses in actual visual and auditory evidence rather than metadata or descriptions [README.md:23-25]().

| Feature | Description |
| :--- | :--- |
| **Broad Support** | Handles local files (`.mp4`, `.mov`, etc.) and URLs from hundreds of sites via `yt-dlp` [README.md:45](). |
| **Visual Context** | Automatically extracts a budget-aware set of frames (up to 100 in balanced mode) and presents them to Claude as images [README.md:57-63](). |
| **Frame Deduplication** | Grayscale thumbnail comparison (16x16) to drop near-duplicate frames, ensuring the token budget is spent on distinct content [CHANGELOG.md:9](), [README.md:67-79](). |
| **Two-Tier Audio** | Attempts to pull native captions first (free/fast); falls back to Whisper transcription if needed [README.md:48](). |
| **Detail Dials** | Four modes (`transcript`, `efficient`, `balanced`, `token-burner`) to trade speed and tokens for fidelity [CHANGELOG.md:8](). |

Sources: [README.md:23-79](), [CHANGELOG.md:8-13]()

### Integration Ecosystem

The codebase is structured as a self-contained package in `skills/watch/` to serve multiple environments [CHANGELOG.md:16]().

#### Natural Language to Code Entity Mapping

The following diagram illustrates how user intent in different Claude environments maps to specific entry points and manifests in the codebase.

**Environment Entry Points**
```mermaid
graph TD
    subgraph "Claude Code Plugin"
        A["User types /watch"] --> B["SKILL.md (frontmatter)"]
        B --> C["skills/watch/scripts/watch.py"]
        D[".claude-plugin/plugin.json"] -- "Manifest" --> A
    end

    subgraph "claude.ai (Web Skill)"
        E["User uploads watch.skill"] --> F["SKILL.md (Read by LLM)"]
        F -- "Tool Call" --> C
    end

    subgraph "Agent Skills (Codex/Cursor)"
        H["npx skills add"] --> I[".codex-plugin/plugin.json"]
        I -- "Points to" --> J["skills/watch/"]
        J --> C
    end

    C --> K["scripts/setup.py"]
    C --> L["scripts/download.py"]
    C --> M["scripts/frames.py"]
    C --> N["scripts/transcribe.py"]
```
Sources: [AGENTS.md:5-15](), [CHANGELOG.md:16-18](), [README.md:5-17]()

### High-Level Processing Pipeline

When a user invokes `/watch`, the `watch.py` orchestrator manages a sequential pipeline. The system transitions from raw input (URL/Path) to a structured Markdown report that Claude consumes to "read" the video.

**Processing Flow: Input to LLM Handoff**
```mermaid
flowchart LR
    subgraph "Input Phase"
        Input["URL / Local Path"] --> Orchestrator["watch.py"]
    end

    subgraph "Processing Phase"
        Orchestrator --> Downloader["download.py (yt-dlp)"]
        Orchestrator --> Extractor["frames.py (ffmpeg)"]
        Orchestrator --> Transcriber["transcribe.py / whisper.py"]
    end

    subgraph "Output Phase"
        Downloader --> Report["Markdown Report"]
        Extractor --> Report
        Transcriber --> Report
        Report --> Claude["Claude Read Tool"]
    end
```
Sources: [README.md:43-52](), [AGENTS.md:7-9](), [CHANGELOG.md:8-11]()

### Documentation Map

This wiki is organized into detailed sections covering installation, usage, and the technical internals of the processing pipeline.

#### [Getting Started & Installation](#1.1)
Covers the setup process for all supported platforms. It explains how `scripts/setup.py` performs preflight checks and how the `SessionStart` hook ensures dependencies like `ffmpeg` and `yt-dlp` are present [AGENTS.md:27-32]().
*   **Key Files:** `skills/watch/scripts/setup.py` [skills/watch/scripts/setup.py:1-10](), `hooks/hooks.json` [hooks/hooks.json:1-5](), `hooks/scripts/check-setup.sh` [hooks/scripts/check-setup.sh:1-10]().

#### [Usage Guide](#1.2)
A comprehensive reference for the `/watch` command. This page details all CLI flags, including frame budgeting (`--max-frames`), temporal windowing (`--start`/`--end`), and the new `--detail` modes [CHANGELOG.md:8-11]().
*   **Key Files:** `skills/watch/scripts/watch.py` [skills/watch/scripts/watch.py:1-20](), `README.md` [README.md:27-41]().

---
**Next Page:** [Getting Started & Installation](#1.1)

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [skills/watch/scripts/setup.py](skills/watch/scripts/setup.py)

</details>



This page provides a technical guide for installing the `/watch` skill across all supported platforms. It details the installation mechanisms for Claude Code, claude.ai, and Codex, the dependency resolution logic, and the first-run configuration state machine.

## Installation Methods

The `/watch` skill is distributed through several channels, each targeting a different surface within the Claude ecosystem.

### Claude Code (CLI)
Claude Code uses a plugin marketplace model. Installation is handled by the `claude` CLI, which fetches the manifest and registers the slash command.

```bash
/plugin marketplace add bradautomates/claude-video
/plugin install watch@claude-video
```
The installation is backed by the `.claude-plugin/plugin.json` manifest [AGENTS.md:12-12](). Unlike earlier versions, `/watch` is now derived directly from `SKILL.md` frontmatter (`name: watch` + `user-invocable: true`) rather than a separate command file [AGENTS.md:21-23]().

### Codex, Cursor & Agent Skills
For hosts following the [Agent Skills](https://agentskills.io) standard, the `npx` installer handles global or project-scoped installation.
```bash
npx skills add bradautomates/claude-video -g
```
This installer uses the `.codex-plugin/plugin.json` manifest, which points the CLI to the `skills/` directory [AGENTS.md:13-13]().

### claude.ai (Web)
For the web interface, the project is bundled into a single `.skill` file. This is a zip archive containing the scripts and the `SKILL.md` contract.
1. Build the bundle locally using `skills/watch/scripts/build-skill.sh` or download from a GitHub release [AGENTS.md:39-41]().
2. Upload via **Settings → Capabilities → Skills** [README.md:17-17]().
3. **Requirement:** "Code execution and file creation" must be enabled, as the skill executes local binaries [README.md:19-19]().

**Sources:** [README.md:5-17](), [AGENTS.md:1-32](), [AGENTS.md:39-41]()

---

## Dependency Requirements

The system relies on three primary external binaries which must be available in the system `PATH`:

| Binary | Purpose |
| :--- | :--- |
| `ffmpeg` | Frame extraction and audio transcoding [README.md:47-48](). |
| `ffprobe` | Metadata extraction (duration, resolution, fps) [skills/watch/scripts/setup.py:35-35](). |
| `yt-dlp` | Video downloading and native caption extraction [README.md:46-46](). |

**Sources:** [skills/watch/scripts/setup.py:35-35](), [README.md:43-52]()

---

## The Preflight System (`setup.py`)

Before any video processing occurs, the system executes a preflight check via `skills/watch/scripts/setup.py`. This script manages the "Ready" state of the environment and handles automated installation where possible.

### Preflight Logic Flow
The following diagram illustrates how `_status()` determines the system state and how the orchestrator reacts to it.

**System Readiness State Machine**
```mermaid
graph TD
    Start["Call _status()"] --> BinCheck["_check_binaries()"]
    BinCheck --> KeyCheck["_have_api_key()"]
    
    BinCheck -- "Missing Binaries" --> StateNeedsInstall["status: needs_install"]
    KeyCheck -- "No API Keys" --> StateNeedsKey["status: needs_key"]
    
    StateNeedsInstall -- "And No Keys" --> StateBoth["status: needs_install_and_key"]
    BinCheck -- "All Found" --> BinOk["OK"]
    KeyCheck -- "Key Found" --> KeyOk["OK"]
    
    BinOk & KeyOk --> StateReady["status: ready"]

    StateReady --> Exit0["Exit 0 (Silent)"]
    StateNeedsInstall & StateNeedsKey & StateBoth --> Prompt["Prompt User / Auto-Install"]
```
**Sources:** [skills/watch/scripts/setup.py:5-18](), [skills/watch/scripts/setup.py:218-245]()

### Platform-Specific Installation
The installer (`setup.py` without flags) attempts to resolve missing dependencies based on the host OS:
* **macOS:** Automatically invokes `brew install` if Homebrew is present [skills/watch/scripts/setup.py:180-194]().
* **Linux:** Provides `apt` or `dnf` hints for `ffmpeg` and `pipx` hints for `yt-dlp` [skills/watch/scripts/setup.py:197-204]().
* **Windows:** Provides `winget` hints [skills/watch/scripts/setup.py:207-215]().

**Sources:** [skills/watch/scripts/setup.py:166-216]()

---

## First-Run Experience & Configuration

The system uses a marker in the environment configuration to distinguish between a fresh install and an active session.

### Configuration Scaffolding
1. **Directory:** `~/.config/watch/` [skills/watch/scripts/setup.py:36-36]().
2. **Environment File:** `.env` (created with `0600` permissions) [skills/watch/scripts/setup.py:133-138]().
3. **Setup Marker:** Once the installer finishes, it appends `SETUP_COMPLETE=true` to the `.env` file [skills/watch/scripts/setup.py:142-163]().

### API Key Management
The system checks for `GROQ_API_KEY` or `OPENAI_API_KEY` in the process environment or the `.env` file [skills/watch/scripts/setup.py:92-113](). These keys are used for the Whisper fallback when native captions are unavailable.

**Configuration Data Flow**
```mermaid
graph LR
    subgraph "Environment Storage"
        ENV_VAR["Process Environment"]
        DOT_ENV["~/.config/watch/.env"]
    end

    subgraph "skills/watch/scripts/setup.py"
        READ_KEY["_read_env_key()"]
        SCAFFOLD["_scaffold_env()"]
        MARKER["_write_setup_complete()"]
    end

    ENV_VAR --> READ_KEY
    DOT_ENV --> READ_KEY
    READ_KEY --> HAS_KEY{"Key Found?"}
    HAS_KEY -- "No" --> SCAFFOLD
    SCAFFOLD --> DOT_ENV
    MARKER --> DOT_ENV
```
**Sources:** [skills/watch/scripts/setup.py:36-59](), [skills/watch/scripts/setup.py:92-121](), [skills/watch/scripts/setup.py:129-163]()

### Session Hooks
Claude Code utilizes a `SessionStart` hook defined in `hooks/hooks.json` [AGENTS.md:11-11](). This hook triggers a shell script that performs a silent preflight check. If dependencies are missing or the `SETUP_COMPLETE` flag is absent, the user is notified immediately upon starting the session.

**Sources:** [AGENTS.md:11-11](), [skills/watch/scripts/setup.py:124-126]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [skills/watch/SKILL.md](skills/watch/SKILL.md)

</details>



The `/watch` command is the primary entry point for the Claude Video skill. It orchestrates a multi-stage pipeline—downloading, frame extraction, and transcription—to provide Claude with the visual and auditory context of a video.

## Basic Invocation

The command is invoked via a slash command in supported environments (Claude Code, claude.ai, Codex). It accepts a single mandatory source argument and an optional natural language question.

```bash
/watch <video-url-or-path> [question]
```

**Implementation Detail:**
The slash command is defined via `SKILL.md` frontmatter [skills/watch/SKILL.md:2-12](), which the host harness uses to execute the bundled scripts. Before processing the video, the system performs a silent preflight check using `scripts/setup.py --check` to ensure all binary dependencies (`ffmpeg`, `yt-dlp`) are present [skills/watch/SKILL.md:39-66]().

### Data Flow Overview

The following diagram illustrates the flow from user input to the final Markdown report generated for Claude.

**Command Execution Flow**
```mermaid
graph TD
    User["User Input"] -- "/watch URL [question]" --> Harness["Skill Harness (Claude Code/Codex)"]
    Harness -- "executes" --> Orchestrator["skills/watch/scripts/watch.py"]
    Orchestrator -- "1. Preflight" --> Setup["skills/watch/scripts/setup.py --check"]
    Orchestrator -- "2. Download" --> DL["skills/watch/scripts/download.py"]
    Orchestrator -- "3. Metadata" --> Meta["skills/watch/scripts/frames.py:get_metadata"]
    Orchestrator -- "4. Extract" --> Frames["skills/watch/scripts/frames.py:extract"]
    Orchestrator -- "5. Transcribe" --> Trans["scripts/transcribe.py / scripts/whisper.py"]
    Orchestrator -- "6. Report" --> Final["Markdown Output to Claude"]
```
Sources: [skills/watch/scripts/watch.py:65-188](), [skills/watch/SKILL.md:39-66](), [README.md:43-52]()

## CLI Flags Reference

`scripts/watch.py` supports several flags to tune the extraction density and resource consumption.

| Flag | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--start` | `str` | `None` | Start time (format: `SS`, `MM:SS`, or `HH:MM:SS`). [skills/watch/scripts/watch.py:28]() |
| `--end` | `str` | `None` | End time (format: `SS`, `MM:SS`, or `HH:MM:SS`). [skills/watch/scripts/watch.py:29]() |
| `--detail` | `choice`| `balanced` | Detail level: `transcript`, `efficient`, `balanced`, `token-burner`. [skills/watch/scripts/watch.py:30]() |
| `--max-frames` | `int` | `None` | Override the mode's default cap (e.g., 50 for efficient, 100 for balanced). [skills/watch/scripts/watch.py:32]() |
| `--resolution`| `int` | `512` | Width of extracted JPEG frames. [skills/watch/scripts/watch.py:33]() |
| `--fps` | `float`| `None` | Manual FPS override (clamped to 2.0 fps max). [skills/watch/scripts/watch.py:34]() |
| `--timestamps`| `str` | `None` | Comma-separated absolute timestamps to capture. [skills/watch/scripts/watch.py:35]() |
| `--no-dedup` | `bool` | `False` | Disable the 16x16 grayscale frame deduplication pass. [skills/watch/scripts/watch.py:37]() |
| `--no-whisper`| `bool` | `False` | Disable Whisper fallback if captions are missing. [skills/watch/scripts/watch.py:40]() |

Sources: [skills/watch/scripts/watch.py:25-45](), [CHANGELOG.md:8-12]()

## Detail Modes & Budgeting

The system uses a "detail dial" to manage token costs and visual fidelity. The `--detail` flag determines the frame selection strategy and the default budget cap.

### Detail Mode Comparison

| Mode | Strategy | Default Cap | Use Case |
| :--- | :--- | :--- | :--- |
| `transcript` | Captions only | 0 | Fast summary when visual context isn't needed. |
| `efficient` | Keyframes only | 50 | Fast processing, captures major scene transitions. |
| `balanced` | Scene-aware | 100 | Default; uses scene detection + uniform fallback. |
| `token-burner`| Scene-aware | Uncapped | Maximum fidelity for complex visual analysis. |

Sources: [CHANGELOG.md:8-9](), [README.md:84-88]()

### Automatic FPS & Deduplication
The `auto_fps` logic in `scripts/frames.py` ensures the budget is distributed across the video duration [README.md:53-65](). Before the final report, a deduplication pass compares 16x16 grayscale thumbnails of frames; if the mean absolute difference is `≤ 2.0`, the frame is dropped as a near-duplicate [README.md:67-79]().

**Entity Mapping: Detail and Sampling**
```mermaid
graph LR
    subgraph "Natural Language Intent"
        T["'Just give me the text'"]
        B["'What happened in this video?'"]
        TB["'Analyze every single frame'"]
    end

    subgraph "Code Entity Space (scripts/watch.py)"
        DT_T["--detail transcript"]
        DT_B["--detail balanced"]
        DT_TB["--detail token-burner"]
    end

    subgraph "Processing Logic (scripts/frames.py)"
        AF["auto_fps()"]
        SC["scene_detection"]
        DEDUP["deduplicate_frames()"]
    end

    T --> DT_T
    B --> DT_B
    TB --> DT_TB
    DT_B --> AF
    DT_B --> SC
    AF --> DEDUP
    SC --> DEDUP
```
Sources: [skills/watch/scripts/watch.py:102-125](), [CHANGELOG.md:8-12](), [README.md:69-73]()

## Usage Examples

### 1. Focused Analysis of a Segment
To analyze a specific interaction, use `--start` and `--end`. This triggers a denser sampling budget for that range.
```bash
/watch https://youtu.be/abc --start 01:00 --end 01:30 "What is the speaker holding?"
```
*   **Result:** Samples the 30-second window at up to 2.0 fps [README.md:65]().

### 2. Capturing Specific Timestamps
If you know exactly when events occur, use `--timestamps`.
```bash
/watch my_video.mp4 --timestamps 12,45,102 --detail transcript
```
*   **Result:** Only extracts frames at 12s, 45s, and 1m42s, plus the full transcript [CHANGELOG.md:11]().

### 3. Handling Long Videos
For videos over 10 minutes, the `balanced` mode will issue a "sparse scan" warning. Use `token-burner` if you need every scene change.
```bash
/watch https://youtu.be/long-tutorial --detail token-burner
```
*   **Result:** Overrides the 100-frame cap to provide comprehensive coverage [CHANGELOG.md:20](), [README.md:63]().

## Known Limits

*   **Maximum FPS:** Sampling is strictly capped at **2.0 fps** (one frame every 0.5 seconds) to prevent token explosion [README.md:65]().
*   **Image Dimensions:** Frames are resized to a width of 512px by default and clamped to a maximum height of 1998px for Claude compatibility [README.md:47]().
*   **Whisper File Size:** Audio is auto-chunked if it exceeds the 25 MB API limit [CHANGELOG.md:10]().
*   **Windows Interpretation:** On Windows, scripts must be invoked with `python` instead of `python3` [skills/watch/SKILL.md:41-45]().

Sources: [README.md:47-65](), [CHANGELOG.md:10](), [skills/watch/SKILL.md:41-45]()

---

# Page: Architecture & Processing Pipeline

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

# Page: Orchestrator: watch.py

# Orchestrator: watch.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/watch/scripts/config.py](skills/watch/scripts/config.py)
- [skills/watch/scripts/watch.py](skills/watch/scripts/watch.py)

</details>



The `skills/watch/scripts/watch.py` script serves as the central controller and entry point for the `claude-video` pipeline. It is responsible for coordinating the download, frame extraction, and transcription processes, ultimately generating a Markdown report that Claude consumes to "see" and "hear" a video.

## Pipeline Sequence

The orchestrator follows a strict linear sequence to process a video request. It manages state using a temporary working directory and handles the handoff between specialized sub-modules.

### System Flow: Natural Language to Code Execution

This diagram illustrates how a user's intent (Natural Language Space) is translated into specific function calls and logic within `watch.py` (Code Entity Space).

| Intent | Code Entity / Action |
| :--- | :--- |
| "Watch this YouTube link" | `is_url()` check [skills/watch/scripts/watch.py:90]() and `fetch_captions()` / `download()` calls [skills/watch/scripts/watch.py:99, 121]() |
| "Show me the first 10 seconds" | `parse_time()` for `--start` and `--end` [skills/watch/scripts/watch.py:140-141]() |
| "Give me high detail" | `detail` choice [skills/watch/scripts/watch.py:72]() mapping to `frame_cap()` [skills/watch/scripts/watch.py:73]() |
| "What was said?" | `parse_vtt()` [skills/watch/scripts/watch.py:102]() or `transcribe_video()` fallback [skills/watch/scripts/watch.py:220]() |

Sources: `[skills/watch/scripts/watch.py:25-240]()`, `[skills/watch/scripts/config.py:65-74]()`

### Execution Logic Diagram

Title: watch.py Execution Flow
```mermaid
graph TD
    A["main() Entry"] --> B["argparse.ArgumentParser"]
    B --> C["config.get_config()"]
    C --> D["Work Dir Setup (tempfile.mkdtemp)"]
    D --> E["download.fetch_captions()"]
    E --> F{"detail == 'transcript'?"}
    F -- "Yes & No Cues" --> G["Download Audio Only"]
    F -- "No" --> H["download.download() Video"]
    G --> I["frames.get_metadata()"]
    H --> I
    I --> J{"Is Range Focused?"}
    J -- "Yes (--start/--end)" --> K["frames.auto_fps_focus()"]
    J -- "No" --> L["frames.auto_fps()"]
    K --> M["Frame Extraction Logic"]
    L --> M
    M --> N["transcribe.filter_range()"]
    N --> O{"Whisper Fallback?"}
    O -- "Needed" --> P["whisper.transcribe_video()"]
    O -- "Not Needed" --> Q["Markdown Report Generation"]
    P --> Q
    Q --> R["Stdout to Claude"]
```
Sources: `[skills/watch/scripts/watch.py:25-277]()`

## Working-Directory Management

The script creates a dedicated working directory for every invocation to prevent file collisions and ensure a clean environment for `ffmpeg` and `yt-dlp`.

- **Default Behavior**: If `--out-dir` is not provided, it uses `tempfile.mkdtemp(prefix="watch-")` [skills/watch/scripts/watch.py:86]().
- **Manual Override**: Users can specify a directory via `--out-dir`, which is resolved and created if it doesn't exist [skills/watch/scripts/watch.py:83-87]().
- **Sub-directories**: Inside the work dir, the script creates `download/` [skills/watch/scripts/watch.py:99]() and `frames/` [skills/watch/scripts/watch.py:214]() as needed.

Sources: `[skills/watch/scripts/watch.py:83-88]()`

## Frame Budget & Scaling Logic

A core responsibility of the orchestrator is balancing visual detail against Claude's token limits. It calculates a "budget" based on the `detail` level or manual overrides.

| Mode | Function | Strategy | Default Cap |
| :--- | :--- | :--- | :--- |
| **efficient** | `frame_cap()` | Fast keyframes. | 50 frames [skills/watch/scripts/config.py:67]() |
| **balanced** | `frame_cap()` | Scene-based or uniform. | 100 frames [skills/watch/scripts/config.py:69]() |
| **token-burner** | `frame_cap()` | Uncapped scene-based. | None [skills/watch/scripts/config.py:71]() |
| **transcript** | `frame_cap()` | No frames (unless cues provided). | None [skills/watch/scripts/config.py:73]() |

The `budget_cap` (default 100) is used by `auto_fps` and `auto_fps_focus` to determine the sampling rate [skills/watch/scripts/watch.py:80, 156, 158]().

Sources: `[skills/watch/scripts/config.py:65-74]()`, `[skills/watch/scripts/watch.py:71-81, 155-162]()`

## Transcript Tier Selection

The orchestrator implements a two-tier system for obtaining video text, prioritizing speed and cost-efficiency.

1.  **Tier 1: Native Captions**: The script first calls `fetch_captions()` [skills/watch/scripts/watch.py:99](). If a subtitle file is found, it uses `parse_vtt()` to extract segments [skills/watch/scripts/watch.py:102]().
2.  **Tier 2: Whisper Fallback**: If no captions exist and `--no-whisper` is not set, it triggers `transcribe_video()` [skills/watch/scripts/watch.py:220](). This uses external APIs (Groq or OpenAI) [skills/watch/scripts/whisper.py:22]().

Sources: `[skills/watch/scripts/watch.py:97-108, 217-230]()`

## Markdown Report Generation

The final output of `watch.py` is a structured Markdown report printed to `stdout`. This report is the primary interface for the LLM.

### Report Structure

- **Metadata Header**: Lists Source, Title, Uploader, Duration, and Resolution [skills/watch/scripts/watch.py:241-255]().
- **Processing Stats**: Displays the number of frames extracted, the effective FPS, and the transcript source [skills/watch/scripts/watch.py:256-264]().
- **Frame List**: A section titled `## Frames` containing a list of local file paths with timestamps (e.g., `[00:05] /tmp/watch-xxx/frames/f_0001.jpg`) [skills/watch/scripts/watch.py:269-272]().
- **Transcript Text**: The formatted dialogue segments from `format_transcript()` [skills/watch/scripts/watch.py:274-277]().

Sources: `[skills/watch/scripts/watch.py:240-277]()`

---

# Page: Video Download: download.py

# Video Download: download.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/watch/scripts/download.py](skills/watch/scripts/download.py)
- [skills/watch/scripts/watch.py](skills/watch/scripts/watch.py)

</details>



The `skills/watch/scripts/download.py` module serves as the ingestion layer for the processing pipeline. It abstracts the difference between remote URLs and local files, ensuring that the orchestrator receives a standardized dictionary containing the video path, metadata, and any available subtitle tracks.

## Core Logic and Data Flow

The primary entry point is the `download()` function [skills/watch/scripts/download.py:165-172](). It performs a protocol check using `is_url()` [skills/watch/scripts/download.py:20-24]() to route the request either to `download_url()` for remote fetching via `yt-dlp` or `resolve_local()` for filesystem path validation.

### Remote Download Pipeline
When a URL is provided, the script invokes `yt-dlp` with a specific set of flags designed to optimize for multimodal LLM analysis:
*   **Resolution Capping**: It requests video with height ≤ 720p to save bandwidth and processing time [skills/watch/scripts/download.py:126]().
*   **Format Normalization**: It forces a merge into an `.mp4` container [skills/watch/scripts/download.py:131]().
*   **Caption Extraction**: It aggressively attempts to fetch manual and auto-generated subtitles in English (`en.*`) in WebVTT format [skills/watch/scripts/download.py:133-137]().
*   **Performance**: It uses `-N 8` for multi-threaded downloading [skills/watch/scripts/download.py:129]().

### Path Resolution and Selection
Because `yt-dlp` can produce multiple files (video, info JSON, multiple subtitle languages), the script includes "picker" logic to identify the best assets:
*   `_pick_video()`: Iterates through common extensions (`.mp4`, `.mkv`, `.webm`, etc.) to find the primary video file [skills/watch/scripts/download.py:55-62]().
*   `_pick_subtitle()`: Prefers English tracks with specific markers (`.en.`, `.en-US.`, `.en-GB.`, `.en-orig.`) but falls back to any available `.vtt` file [skills/watch/scripts/download.py:44-52]().

### Code Entity Mapping: Ingestion Flow
This diagram maps the natural language "Ingestion" concept to the specific functions and external binaries used in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Source String (URL or Path)"]
        Decision{"Is it a URL?"}
        Fetch["Fetch Remote"]
        Locate["Locate Local"]
        MetaOnly["Metadata Only"]
    end

    subgraph "Code Entity Space (skills/watch/scripts/download.py)"
        Input --> Decision
        Decision -- "True" --> download_url["download_url()"]
        Decision -- "False" --> resolve_local["resolve_local()"]
        Decision -- "Transcript Mode" --> fetch_captions["fetch_captions()"]
        
        download_url --> YTDLP[["yt-dlp (External Binary)"]]
        fetch_captions --> YTDLP
        YTDLP --> pick_v["_pick_video()"]
        YTDLP --> pick_s["_pick_subtitle()"]
        YTDLP --> read_i["_read_info()"]
        
        pick_v --> Result["Result Dict"]
        pick_s --> Result
        read_i --> Result
        resolve_local --> Result
    end
```
**Sources:** [skills/watch/scripts/download.py:20-24](), [skills/watch/scripts/download.py:27-41](), [skills/watch/scripts/download.py:44-62](), [skills/watch/scripts/download.py:65-95](), [skills/watch/scripts/download.py:115-162]().

---

## Data Structure: The Result Dictionary

The orchestrator `skills/watch/scripts/watch.py` expects a specific schema from the `download()` and `fetch_captions()` functions [skills/watch/scripts/watch.py:91-129]().

| Key | Type | Description |
| :--- | :--- | :--- |
| `video_path` | `str \| None` | Absolute path to the usable video file. `None` in `fetch_captions`. |
| `subtitle_path` | `str \| None` | Path to the `.vtt` file, if any were found/downloaded. |
| `info` | `dict` | Metadata including `title`, `uploader`, `duration`, and `url`. |
| `downloaded` | `bool` | `True` if fetched from remote, `False` if local or meta-only. |

**Sources:** [skills/watch/scripts/download.py:36-41](), [skills/watch/scripts/download.py:90-95](), [skills/watch/scripts/download.py:157-162]().

---

## Integration with Orchestrator

The orchestrator calls `fetch_captions()` first to check for native subtitles [skills/watch/scripts/watch.py:99](). If the `detail` level is set to `transcript` and native subtitles exist, it may skip the full video download [skills/watch/scripts/watch.py:111-113](). Otherwise, it proceeds to `download()` to fetch the media [skills/watch/scripts/watch.py:121-128]().

### Code Entity Mapping: Orchestrator Handoff
This diagram illustrates how `watch.py` consumes the output of `download.py`.

```mermaid
sequenceDiagram
    participant W as skills/watch/scripts/watch.py
    participant D as skills/watch/scripts/download.py
    participant Y as yt-dlp

    W->>D: fetch_captions(source, work)
    D->>Y: subprocess.run(["yt-dlp", "--skip-download", ...])
    D-->>W: {subtitle_path, info, ...}
    
    alt Needs Video (Frames or No Captions)
        W->>D: download(source, work, audio_only)
        D->>Y: subprocess.run(["yt-dlp", "-f", fmt, ...])
        D-->>W: {video_path, subtitle_path, info, ...}
    end
    
    W->>W: get_metadata(video_path)
    opt if subtitle_path
        W->>W: parse_vtt(subtitle_path)
    end
```
**Sources:** [skills/watch/scripts/watch.py:97-104](), [skills/watch/scripts/watch.py:111-129](), [skills/watch/scripts/download.py:65-95](), [skills/watch/scripts/download.py:115-162]().

---

## Error Handling and Constraints

*   **Missing Binaries**: If `yt-dlp` is not found in the system PATH, the script exits with a user-friendly error message suggesting `brew install` [skills/watch/scripts/download.py:67-68](), [skills/watch/scripts/download.py:120-121]().
*   **Partial Success**: `yt-dlp` may return a non-zero exit code if a specific subtitle variant fails (e.g., due to a 429 rate limit), even if the video download succeeded. `download_url()` handles this by verifying the existence of the video file via `_pick_video()` rather than strictly relying on the exit code [skills/watch/scripts/download.py:147-152]().
*   **Local File Validation**: While it warns if a file extension is not in `VIDEO_EXTS` (e.g., `.mp4`, `.mkv`), it proceeds anyway to allow for unusual but valid containers [skills/watch/scripts/download.py:31-35]().
*   **Metadata Parsing**: The `_read_info` helper safely parses the `video.info.json` generated by `yt-dlp`, falling back to basic URL info if the JSON is malformed or missing [skills/watch/scripts/download.py:98-112]().

**Sources:** [skills/watch/scripts/download.py:17](), [skills/watch/scripts/download.py:27-35](), [skills/watch/scripts/download.py:67-68](), [skills/watch/scripts/download.py:98-112](), [skills/watch/scripts/download.py:147-152]().

---

# Page: Frame Extraction: frames.py

# Frame Extraction: frames.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/watch/scripts/frames.py](skills/watch/scripts/frames.py)
- [tests/test_dedup.py](tests/test_dedup.py)
- [tests/test_frames.py](tests/test_frames.py)
- [tests/test_timestamps.py](tests/test_timestamps.py)

</details>



The `skills/watch/scripts/frames.py` module is responsible for analyzing video containers and extracting visual frames. It implements a duration-aware "frame budget" strategy to ensure that Claude receives enough visual context to answer questions without exceeding token limits or processing capacity. It supports multiple extraction engines, including keyframe extraction, scene-change detection, and uniform sampling, supplemented by a perceptual deduplication layer.

## Metadata Probing

Before extraction, the system uses `ffprobe` to retrieve technical details about the video. This is handled by the `get_metadata()` function [skills/watch/scripts/frames.py:86-119]().

| Field | Source | Description |
| :--- | :--- | :--- |
| `duration_seconds` | `format` or `video_stream` | Total length of the video in seconds [skills/watch/scripts/frames.py:111-111](). |
| `width` / `height` | `video_stream` | Native resolution of the video [skills/watch/scripts/frames.py:114-115](). |
| `codec` | `video_stream` | The video codec (e.g., h264, vp9) [skills/watch/scripts/frames.py:116-116](). |
| `has_audio` | `streams` | Boolean indicating if an audio stream exists [skills/watch/scripts/frames.py:118-118](). |

The function checks for the existence of `ffprobe` via `shutil.which` before execution [skills/watch/scripts/frames.py:87-88]().

**Sources:** [skills/watch/scripts/frames.py:86-119]()

## Time String Parsing

The `parse_time()` function converts various human-readable formats into a float of total seconds [skills/watch/scripts/frames.py:55-75](). It supports:
*   **SS**: Raw seconds (e.g., `"45"`)
*   **MM:SS**: Minutes and seconds (e.g., `"1:30"`)
*   **HH:MM:SS**: Hours, minutes, and seconds (e.g., `"1:02:45"`)

Conversely, `format_time()` converts seconds back into `MM:SS` or `HH:MM:SS` for display in the final markdown report [skills/watch/scripts/frames.py:77-83]().

**Sources:** [skills/watch/scripts/frames.py:55-83]()

## Auto-FPS & Budgeting Algorithms

To balance detail against token cost, `frames.py` calculates an optimal Frames Per Second (FPS) based on the video duration. It distinguishes between a "full scan" and a "focused range."

### Budget Logic Flow

The following diagram illustrates how `watch.py` decides which budgeting algorithm to invoke based on user input.

**Title: Frame Budget Strategy Selection**
```mermaid
graph TD
    subgraph "watch.py logic"
        START["/watch invocation"] --> ARGS["Parse --start / --end"]
        ARGS --> FOCUS_CHECK{"Is start or end set?"}
    end

    subgraph "frames.py Algorithms"
        FOCUS_CHECK -- "Yes" --> FOCUS["auto_fps_focus()"]
        FOCUS_CHECK -- "No" --> FULL["auto_fps()"]
        
        FOCUS --> CLAMP["_clamp_fps()"]
        FULL --> CLAMP
        
        CLAMP --> RESULT["fps, target_count"]
    end

    subgraph "ffmpeg Parameters"
        RESULT --> EXTRACT["extract()"]
    end
```
**Sources:** [skills/watch/scripts/watch.py:126-136](), [skills/watch/scripts/frames.py:122-160]()

### Budget Tables

Both algorithms target a specific number of frames (`target`) and then calculate the required FPS to hit that target over the `duration_seconds` [skills/watch/scripts/frames.py:138-159]().

#### Full Video Scan (`auto_fps`)
Used when no specific time range is requested [skills/watch/scripts/frames.py:122-139]().

| Duration | Target Frame Count | Density |
| :--- | :--- | :--- |
| ≤ 30s | ~12 to 30 frames | High |
| 30s - 60s | 40 frames | Medium-High |
| 1m - 3m | 60 frames | Medium |
| 3m - 10m | 80 frames | Low |
| > 10m | 100 frames | Sparse Scan |

#### Focused Range (`auto_fps_focus`)
Used when the user provides `--start` or `--end` [skills/watch/scripts/watch.py:128-129](). This assumes the user is "zooming in" on a specific event.

| Duration | Target Frame Count | Density |
| :--- | :--- | :--- |
| ≤ 5s | ~30 frames (6 fps) | Ultra-Dense |
| 5s - 15s | ~60 frames (4 fps) | Very Dense |
| 15s - 30s | 60 frames | Dense |
| 30s - 60s | 80 frames | Dense |
| > 1m | 100 frames | Max Detail |

**Note:** All results are passed through `_clamp_fps()`, which enforces a hard ceiling of **2.0 FPS** (`MAX_FPS`) to prevent excessive token usage on very short clips [skills/watch/scripts/frames.py:19-19](), [skills/watch/scripts/frames.py:49-53]().

**Sources:** [skills/watch/scripts/frames.py:19-19](), [skills/watch/scripts/frames.py:49-53](), [skills/watch/scripts/frames.py:122-160]()

## Extraction Implementation

The `extract()` function invokes `ffmpeg` to generate JPEG images [skills/watch/scripts/frames.py:162-207]().

### FFmpeg Invocation Details
The command is constructed with specific flags for performance and compatibility:
1.  **Fast Seek**: `-ss` is placed *before* `-i` to snap to the nearest keyframe quickly [skills/watch/scripts/frames.py:187-188]().
2.  **Filter Graph**: Uses `-vf "fps={fps},{_scale_filter(resolution)}"` to set the extraction rate and resize frames [skills/watch/scripts/frames.py:194-194]().
3.  **Scaling**: `_scale_filter` ensures frames do not exceed `MAX_READ_DIMENSION` (1998px) and are divisible by 2 [skills/watch/scripts/frames.py:30-30](), [skills/watch/scripts/frames.py:42-46]().
4.  **Frame Limit**: `-frames:v {max_frames}` ensures `ffmpeg` stops once the budget is met [skills/watch/scripts/frames.py:195-195]().
5.  **Quality**: `-q:v 4` provides a balance between image clarity and file size [skills/watch/scripts/frames.py:196-196]().

**Title: Frame Extraction Data Flow**
```mermaid
graph LR
    subgraph "Input Space"
        VP["video_path"]
        ST["start_seconds"]
        EN["end_seconds"]
    end

    subgraph "Logic (frames.py)"
        EXT["extract() function"]
        PAT["frame_%04d.jpg pattern"]
    end

    subgraph "External Process (ffmpeg)"
        FF["ffmpeg -i ... -vf fps=..."]
    end

    subgraph "Output Space (work/frames/)"
        F1["frame_0001.jpg"]
        F2["frame_0002.jpg"]
        META["list[dict] with timestamps"]
    end

    VP --> EXT
    ST --> EXT
    EN --> EXT
    EXT --> FF
    FF --> PAT
    PAT --> F1
    PAT --> F2
    F1 --> META
    F2 --> META
```

### Return Schema
The function returns a list of dictionaries, each representing a frame [skills/watch/scripts/frames.py:202-207]():
```python
{
    "index": 0,
    "timestamp_seconds": 12.5, # Offset + (index / fps)
    "path": "/tmp/watch-xyz/frames/frame_0000.jpg",
    "reason": "uniform"
}
```

**Sources:** [skills/watch/scripts/frames.py:162-207](), [skills/watch/scripts/frames.py:42-46]()

## Perceptual Deduplication

To avoid sending redundant visual information (e.g., a static screen recording), `frames.py` includes a `dedupe_perceptual()` function [skills/watch/scripts/frames.py:408-435]().

1.  **Thumbnailing**: Each extracted frame is downscaled to a `DEDUP_THUMB` x `DEDUP_THUMB` (16x16) grayscale buffer [skills/watch/scripts/frames.py:37-37](), [skills/watch/scripts/frames.py:388-406]().
2.  **Delta Calculation**: The `_frame_delta()` function computes the mean absolute per-pixel difference between two thumbnails [skills/watch/scripts/frames.py:355-364]().
3.  **Greedy Dropping**: `_dedupe_by_deltas()` iterates through frames, dropping those whose delta from the *last kept* frame is below `DEDUP_THRESHOLD` (2.0) [skills/watch/scripts/frames.py:38-38](), [skills/watch/scripts/frames.py:367-385]().

**Sources:** [skills/watch/scripts/frames.py:355-435](), [skills/watch/scripts/frames.py:37-38]()

---

# Page: Transcription Pipeline: transcribe.py & whisper.py

# Transcription Pipeline: transcribe.py & whisper.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/watch/scripts/transcribe.py](skills/watch/scripts/transcribe.py)
- [skills/watch/scripts/whisper.py](skills/watch/scripts/whisper.py)
- [tests/test_whisper.py](tests/test_whisper.py)

</details>



The transcription pipeline is a two-tier system designed to provide high-quality, timestamped text evidence for video analysis. It prioritizes local processing of native subtitles (WebVTT) via `transcribe.py` and falls back to remote AI transcription via `whisper.py` when native captions are unavailable.

## Pipeline Architecture

The pipeline follows a "Native-First" strategy. If `download.py` successfully fetches a `.vtt` file, the system uses the lightweight parser. If not, it triggers a sophisticated audio extraction and remote API submission process.

### Tier 1: WebVTT Parsing (`transcribe.py`)
This module handles the parsing and cleaning of subtitle files. It is specifically optimized for YouTube auto-generated captions, which often contain "rolling duplicates" where words are repeated across multiple cues as they scroll on screen.

- **Parsing:** The `parse_vtt` function [skills/watch/scripts/transcribe.py:24-52]() uses regex to identify timestamps and clean HTML-like tags (e.g., `<c>`) from the text.
- **Deduplication:** The `_dedupe` function [skills/watch/scripts/transcribe.py:55-67]() collapses consecutive segments if the text is identical or if a segment is a prefix of the following one.
- **Range Filtering:** The `filter_range` function [skills/watch/scripts/transcribe.py:70-80]() ensures the transcript only contains segments overlapping the user-requested `--start` and `--end` times.

### Tier 2: Whisper Fallback (`whisper.py`)
When native captions are missing, `whisper.py` provides a robust interface to Groq or OpenAI Whisper APIs. It is implemented using only the Python standard library to minimize dependency overhead.

- **Audio Extraction:** Uses `ffmpeg` to extract a highly optimized mono 16kHz MP3 [skills/watch/scripts/whisper.py:115-139](). This format results in a tiny payload (~480 KB/min), ensuring fast uploads and compatibility with API limits.
- **Chunking Logic:** To stay under the 25 MB API limit, the pipeline uses `plan_chunks` [skills/watch/scripts/whisper.py:40-62]() to calculate split points and `split_audio` [skills/watch/scripts/whisper.py:164-198]() to perform a lossless stream-copy split using `ffmpeg`.
- **Multi-backend Support:** The `load_api_key` function [skills/watch/scripts/whisper.py:65-112]() searches environment variables and `.env` files for `GROQ_API_KEY` or `OPENAI_API_KEY`, preferring Groq for its speed.
- **Multipart Upload:** Since it avoids external SDKs, the script manually constructs `multipart/form-data` payloads in `_build_multipart` [skills/watch/scripts/whisper.py:201-229]().
- **Retry Logic:** Implements exponential backoff and rate-limit handling (429 errors) in `_post_whisper` [skills/watch/scripts/whisper.py:237-291]().

## Data Flow & Entity Mapping

The following diagrams illustrate how the transcription logic transitions from high-level requirements to specific code entities.

### Transcription Strategy Selection
This diagram shows how the system decides between the two transcription tiers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User provides Video URL/Path"]
        CapCheck{"Are Native Captions available?"}
    end

    subgraph "Code Entity Space (watch.py & download.py)"
        W_EXEC["watch.py"]
        D_EXEC["download.py"]
        VTT_FILE["Subtitle File (.vtt)"]
    end

    subgraph "Code Entity Space (transcribe.py & whisper.py)"
        T_PARSE["transcribe.parse_vtt()"]
        W_TRANS["whisper.transcribe()"]
        W_EXTRACT["whisper.extract_audio()"]
    end

    Input --> W_EXEC
    W_EXEC --> D_EXEC
    D_EXEC --> CapCheck
    CapCheck -- "Yes" --> VTT_FILE
    VTT_FILE --> T_PARSE
    CapCheck -- "No" --> W_EXTRACT
    W_EXTRACT --> W_TRANS
```
Sources: [skills/watch/scripts/transcribe.py:24-24](), [skills/watch/scripts/whisper.py:115-115](), [skills/watch/scripts/whisper.py:331-331]()

### Whisper API Request Flow
This diagram details the internal operations of the Whisper fallback tier, including chunking and API interaction.

```mermaid
graph TD
    subgraph "Natural Language Space"
        AudioReq["Prepare Audio for API"]
        ChunkPlan["Plan and Split Audio"]
        NetReq["Send to Whisper API"]
    end

    subgraph "Code Entity Space (whisper.py)"
        FFMPEG_EXT["extract_audio()"]
        PLAN["plan_chunks()"]
        SPLIT["split_audio()"]
        POST["_post_whisper()"]
        KEY_LOAD["load_api_key()"]
        RETRY["_retry_after()"]
    end

    AudioReq --> FFMPEG_EXT
    FFMPEG_EXT --> PLAN
    PLAN --> SPLIT
    SPLIT --> POST
    KEY_LOAD --> POST
    POST --> NetReq
    NetReq -- "429 Error" --> RETRY
    RETRY --> POST
```
Sources: [skills/watch/scripts/whisper.py:40-40](), [skills/watch/scripts/whisper.py:65-65](), [skills/watch/scripts/whisper.py:115-115](), [skills/watch/scripts/whisper.py:164-164](), [skills/watch/scripts/whisper.py:237-237](), [skills/watch/scripts/whisper.py:307-307]()

## Implementation Details

### Normalization of Output
Both `transcribe.py` and `whisper.py` return data in a standardized format: a list of dictionaries containing `start`, `end`, and `text` keys. This allows the orchestrator to use the same downstream functions for formatting regardless of the source.

| Feature | `transcribe.py` | `whisper.py` |
| :--- | :--- | :--- |
| **Input** | `.vtt` file path | Video file path |
| **Processing** | Regex + deduplication | `ffmpeg` + HTTP POST |
| **Dependencies** | Standard library | `ffmpeg` + `ffprobe` binaries |
| **Backend** | Local | Groq or OpenAI |
| **Large Files** | N/A | Auto-chunking via `plan_chunks` |

### Key Functions

#### `transcribe.py`
- `_dedupe(segments)`: Essential for YouTube auto-subs. It handles the "scrolling" effect where the same sentence appears in three consecutive cues with one new word added each time [skills/watch/scripts/transcribe.py:55-67]().
- `format_transcript(segments)`: Converts the internal segment list into the human-readable string (e.g., `[00:12] Hello world`) seen by the LLM [skills/watch/scripts/transcribe.py:83-89]().

#### `whisper.py`
- `extract_audio(video_path, out_path)`: Uses specific flags (`-ar 16000 -ac 1 -b:a 64k`) to ensure the resulting MP3 is small enough to avoid payload size limits [skills/watch/scripts/whisper.py:121-133]().
- `transcribe_chunks(chunks, transcriber_fn)`: A wrapper that processes individual audio chunks, shifts their timestamps relative to the original video start using `shift_segments`, and merges them into a single timeline [skills/watch/scripts/whisper.py:354-386]().
- `_post_whisper(...)`: Includes a custom `User-Agent` to avoid Cloudflare WAF blocks that often target default Python `urllib` headers [skills/watch/scripts/whisper.py:244-251]().

Sources: [skills/watch/scripts/transcribe.py:1-96](), [skills/watch/scripts/whisper.py:1-404](), [tests/test_whisper.py:16-157]()

---

# Page: Environment Setup & Configuration

# Environment Setup & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [hooks/hooks.json](hooks/hooks.json)
- [skills/watch/scripts/config.py](skills/watch/scripts/config.py)
- [skills/watch/scripts/setup.py](skills/watch/scripts/setup.py)

</details>



The `claude-video` (/watch) system relies on a robust preflight and configuration subsystem designed to ensure that all binary dependencies and API credentials are in place before video processing begins. This subsystem is built on three core principles: silent success to minimize LLM noise, idempotency for safe re-runs, and secure-by-default file permissions for sensitive API keys [skills/watch/scripts/setup.py:9-18]().

The configuration is primarily managed through a central environment file located at `~/.config/watch/.env` [skills/watch/scripts/config.py:9-10](). This file stores API keys, detail preferences, and the `SETUP_COMPLETE` flag, which distinguishes between a fresh installation and a configured environment [skills/watch/scripts/setup.py:124-127]().

## Configuration Architecture

The setup ecosystem bridges the gap between the user's local shell environment and the Claude-facing tools. It consists of a Python-based installer/checker and a shell-based session hook.

### Setup Entity Mapping
The following diagram illustrates how natural language configuration concepts map to specific code entities and file paths.

**Configuration Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Preflight Check'"]
        B["'API Key Storage'"]
        C["'Installation Wizard'"]
        D["'Session Greeting'"]
    end

    subgraph "Code Entity Space"
        A1["scripts/setup.py --check"]
        B1["~/.config/watch/.env"]
        C1["scripts/setup.py (no flags)"]
        D1["hooks/scripts/check-setup.sh"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    A1 -->|"reads"| B1
    C1 -->|"writes"| B1
    D1 -->|"validates"| B1
```
Sources: [skills/watch/scripts/setup.py:4-15](), [hooks/hooks.json:1-16]()

## Core Components

### Preflight System: `setup.py`
The `skills/watch/scripts/setup.py` script is the primary engine for environment management. It operates in several modes to support both human users and automated LLM interactions:
- **Check Mode (`--check`)**: Returns a specific exit code (0 for ready, 2-4 for specific failures) without stdout noise [skills/watch/scripts/setup.py:5]().
- **JSON Mode (`--json`)**: Emits a machine-readable state machine snapshot for the LLM to parse [skills/watch/scripts/setup.py:6]().
- **Installer Mode**: Interactively installs `ffmpeg`, `ffprobe`, and `yt-dlp` using platform-specific managers like Homebrew (macOS) or providing hints for Linux/Windows [skills/watch/scripts/setup.py:180-216]().

For a deep dive into the state machine and installer logic, see [Preflight System: setup.py](#3.1).

### Session-Start Hook
The system integrates with the Claude Code lifecycle via a `SessionStart` hook defined in `hooks/hooks.json` [hooks/hooks.json:3-15](). This hook triggers a lightweight bash script, `hooks/scripts/check-setup.sh`, every time a new session begins [hooks/hooks.json:9]().

Its purpose is to provide a non-intrusive status update. If the environment is fully configured, it remains silent. If dependencies are missing or permissions are insecure (e.g., `.env` is world-readable), it emits a warning and a corrective action hint.

For details on the hook implementation and binary checks, see [Session-Start Hook](#3.2).

## Dependency & Key Management

The system requires three external binaries and optionally one of two API keys for transcription fallback. Configuration is parsed by `scripts/config.py`, which handles `.env` reading and default detail levels [skills/watch/scripts/config.py:17-45]().

| Category | Requirement | Source / Provider |
| :--- | :--- | :--- |
| **Binaries** | `ffmpeg`, `ffprobe` | Media processing [skills/watch/scripts/setup.py:35]() |
| **Binaries** | `yt-dlp` | Video/Metadata download [skills/watch/scripts/setup.py:35]() |
| **API Keys** | `GROQ_API_KEY` | Preferred Whisper v3 provider [skills/watch/scripts/setup.py:52]() |
| **API Keys** | `OPENAI_API_KEY` | Fallback Whisper provider [skills/watch/scripts/setup.py:53]() |

### State Transition Logic
The system uses a `_status()` internal logic to determine the environment's readiness, which informs both the CLI exit codes and the UI hints.

**Preflight State Machine**
```mermaid
stateDiagram-v2
    [*] --> check_binaries
    check_binaries --> check_keys : binaries_found
    check_binaries --> needs_install : binaries_missing
    
    check_keys --> ready : key_found
    check_keys --> needs_key : key_missing
    
    needs_install --> needs_install_and_key : key_missing
    needs_install --> needs_install : key_found
    
    ready --> [*]
    needs_install_and_key --> [*]
```
Sources: [skills/watch/scripts/setup.py:116-127](), [skills/watch/scripts/setup.py:66-68]()

## File Security
The Python setup script performs security audits on the configuration directory. If `~/.config/watch/.env` is found to have permissions other than `600` (owner read/write only), a warning is issued to `stderr` to prevent accidental exposure of API keys [skills/watch/scripts/setup.py:73-89](). The installer automatically attempts to set these restrictive permissions during scaffolding [skills/watch/scripts/setup.py:135-139]().

Sources: [skills/watch/scripts/setup.py:73-89](), [skills/watch/scripts/setup.py:135-139](), [skills/watch/scripts/config.py:9-10]()

---

# Page: Preflight System: setup.py

# Preflight System: setup.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/watch/scripts/setup.py](skills/watch/scripts/setup.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_setup.py](tests/test_setup.py)

</details>



The preflight system, implemented in `skills/watch/scripts/setup.py`, is the gatekeeper for the `/watch` command. It ensures that all external dependencies (`ffmpeg`, `ffprobe`, `yt-dlp`) are present and that API credentials for transcription backends are configured before video processing begins [skills/watch/scripts/setup.py:2-18]().

## System Overview

The script operates in three primary modes:
1.  **Check Mode (`--check`)**: A silent, high-speed validation used by shell hooks or the LLM before every invocation. It exits with code 0 if ready, or 2/3/4 on failure [skills/watch/scripts/setup.py:5-5]().
2.  **JSON Mode (`--json`)**: Provides a machine-readable state for the LLM to branch logic based on specific environment gaps, including resolved configuration like `watch_detail` [skills/watch/scripts/setup.py:6-6](), [skills/watch/scripts/setup.py:218-228]().
3.  **Installer Mode (Default)**: An interactive or semi-automated routine to install dependencies, scaffold configuration files, and mark the setup as complete [skills/watch/scripts/setup.py:7-7]().

### Preflight State Machine

The core logic resides in the `_status()` function, which evaluates the environment and maps it to a specific state [skills/watch/scripts/setup.py:202-216]().

| State | Condition | Exit Code |
| :--- | :--- | :--- |
| `ready` | Binaries found AND API key present [skills/watch/scripts/setup.py:207-208]() | `0` |
| `needs_install` | Binaries missing but API key present [skills/watch/scripts/setup.py:211-212]() | `2` |
| `needs_key` | Binaries found but API key missing [skills/watch/scripts/setup.py:213-214]() | `3` |
| `needs_install_and_key` | Both binaries and API key missing [skills/watch/scripts/setup.py:209-210]() | `4` |

**Sources:** [skills/watch/scripts/setup.py:5-7](), [skills/watch/scripts/setup.py:202-216]()

## Code Entity Map: Preflight Logic

This diagram bridges the natural language requirements to the specific Python entities in `skills/watch/scripts/setup.py`.

**Entity Mapping: Preflight Logic**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Is it the first time?"]
        B["Are binaries present?"]
        C["Do we have a key?"]
        D["Is the file secure?"]
    end

    subgraph "Code Entity Space (skills/watch/scripts/setup.py)"
        A --> E["is_first_run()"]
        B --> F["_check_binaries()"]
        C --> G["_have_api_key()"]
        D --> H["_check_file_permissions()"]
        
        E -- "reads" --> I["SETUP_COMPLETE"]
        F -- "calls" --> J["shutil.which()"]
        G -- "calls" --> K["_read_env_key()"]
        H -- "checks" --> L["mode & 0o044"]
    end
```
**Sources:** [skills/watch/scripts/setup.py:62-63](), [skills/watch/scripts/setup.py:66-67](), [skills/watch/scripts/setup.py:73-89](), [skills/watch/scripts/setup.py:92-113](), [skills/watch/scripts/setup.py:116-121](), [skills/watch/scripts/setup.py:124-126]()

## Configuration and Security

The system manages configuration via a `.env` file located at `~/.config/watch/.env` [skills/watch/scripts/setup.py:36-37]().

### Scaffolding and Permissions
When the installer runs, it calls `_scaffold_env()` to create the directory and write a template if it does not exist [skills/watch/scripts/setup.py:129-140](). To protect API keys, the script enforces strict file permissions:
*   **Creation**: New files are created with `0o600` (read/write for owner only) [skills/watch/scripts/setup.py:136-138]().
*   **Validation**: Every time `_read_env_key()` accesses the file, it calls `_check_file_permissions()` [skills/watch/scripts/setup.py:98-98]().
*   **Warning**: If the file is group or world-readable (`mode & 0o044`), a warning is emitted to `stderr` once per process [skills/watch/scripts/setup.py:73-87]().

### State Persistence
The script uses a `SETUP_COMPLETE=true` flag within the `.env` file to track whether the user has successfully navigated the installation wizard [skills/watch/scripts/setup.py:124-126](). This allows the system to remain silent on subsequent runs once the environment is "Ready" [skills/watch/scripts/setup.py:10-15](). The `_write_setup_complete()` function handles this idempotently [skills/watch/scripts/setup.py:142-163]().

**Sources:** [skills/watch/scripts/setup.py:36-37](), [skills/watch/scripts/setup.py:73-89](), [skills/watch/scripts/setup.py:98-98](), [skills/watch/scripts/setup.py:129-140](), [skills/watch/scripts/setup.py:142-163]()

## Platform-Specific Installation

The installer adapts its behavior based on the detected operating system via `platform.system()` [skills/watch/scripts/setup.py:240-254]().

**Data Flow: Installation Logic**
```mermaid
graph TD
    START["main()"] --> PLAT["platform.system()"]
    
    PLAT -- "Darwin" --> MAC["_install_macos()"]
    PLAT -- "Linux" --> LIN["_install_hint_linux()"]
    PLAT -- "Windows" --> WIN["_install_hint_windows()"]

    MAC -- "executes" --> BREW["brew install ffmpeg yt-dlp"]
    LIN -- "prints" --> APT["apt/dnf/pip instructions"]
    WIN -- "prints" --> WINGET["winget/pip instructions"]

    BREW --> COMP["_write_setup_complete()"]
    APT --> COMP
    WINGET --> COMP
```

### Implementation Details
*   **macOS**: Uses `Homebrew`. If `brew` is found, it automatically executes the installation command via `subprocess.run` [skills/watch/scripts/setup.py:180-194]().
*   **Linux**: Detects missing packages and provides hints for `apt`, `dnf`, and `pipx` [skills/watch/scripts/setup.py:197-205]().
*   **Windows**: Provides hints for `winget` (e.g., `Gyan.FFmpeg`) and `pip` [skills/watch/scripts/setup.py:207-215]().
*   **Binary Mapping**: The `_brew_pkg()` helper ensures that if either `ffmpeg` or `ffprobe` is missing, the `ffmpeg` package is requested [skills/watch/scripts/setup.py:166-177]().

**Sources:** [skills/watch/scripts/setup.py:166-177](), [skills/watch/scripts/setup.py:180-194](), [skills/watch/scripts/setup.py:197-205](), [skills/watch/scripts/setup.py:207-215](), [skills/watch/scripts/setup.py:240-254]()

## JSON Output Schema

When invoked with `--json`, the script returns a structured object via `json.dumps()` [skills/watch/scripts/setup.py:218-238](). This is specifically designed for the Claude LLM to parse and decide whether to proceed or request user intervention for missing keys.

```json
{
  "status": "ready | needs_install | needs_key | needs_install_and_key",
  "can_proceed": true,
  "first_run": false,
  "setup_complete": true,
  "missing_binaries": [],
  "whisper_backend": "groq",
  "has_api_key": true,
  "watch_detail": "balanced",
  "config_file": "/Users/user/.config/watch/.env",
  "platform": "Darwin"
}
```

**Sources:** [skills/watch/scripts/setup.py:218-238](), [tests/test_setup.py:39-44](), [tests/test_setup.py:53-58]()

---

# Page: Session-Start Hook

# Session-Start Hook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [hooks/hooks.json](hooks/hooks.json)
- [hooks/scripts/check-setup.sh](hooks/scripts/check-setup.sh)

</details>



The **Session-Start Hook** is a preflight mechanism that executes whenever a new Claude Code session begins. It provides a lightweight, non-intrusive check of the environment to ensure that the `/watch` command will function correctly. It is designed to be silent when the system is fully configured but provides actionable hints during the first-run experience or when dependencies are missing.

## Implementation Details

The hook is registered via the standard Claude Code plugin hook manifest and delegates its logic to a specialized shell script.

### Hook Registration: hooks.json
The `hooks/hooks.json` file wires the `SessionStart` event to the check script. It uses the `${CLAUDE_PLUGIN_ROOT}` environment variable to locate the script within the plugin directory and enforces a 5-second timeout to ensure session initialization is not delayed.

[hooks/hooks.json:1-16]()

### Execution Logic: check-setup.sh
The script `hooks/scripts/check-setup.sh` performs the following sequence:
1.  **Permission Check**: Inspects `~/.config/watch/.env` using `stat`. If permissions are not `600` or `400`, it emits a warning to stdout to prevent secret exposure [hooks/scripts/check-setup.sh:10-16]().
2.  **Binary Discovery**: Checks for the presence of `ffmpeg` and `yt-dlp` in the system `PATH` using `command -v` [hooks/scripts/check-setup.sh:37-40]().
3.  **Config Parsing**: Uses an internal `read_key` function (powered by `awk`) to extract `GROQ_API_KEY`, `OPENAI_API_KEY`, and the `SETUP_COMPLETE` flag from the `.env` file without exporting them to the environment [hooks/scripts/check-setup.sh:19-35]().

Sources: [hooks/hooks.json:1-16](), [hooks/scripts/check-setup.sh:1-58]()

## Data Flow & System States

The hook acts as a bridge between the filesystem state (configuration and binaries) and the user's terminal.

### Natural Language to Code Entity Mapping
This diagram maps the high-level system requirements to the specific code entities that validate them during the `SessionStart` event.

**Preflight Validation Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Is the system ready?"]
        B["Are secrets secure?"]
        C["Are tools installed?"]
    end

    subgraph "Code Entity Space"
        A -->|Reads| SC["SETUP_COMPLETE (in .env)"]
        B -->|Checks| STAT["stat -c %a (in check-setup.sh)"]
        C -->|Checks| CV["command -v (ffmpeg/yt-dlp)"]
        
        SC -.->|Parsed by| RK["read_key() function"]
        STAT -.->|Validates| CF["CONFIG_FILE (~/.config/watch/.env)"]
    end
```
Sources: [hooks/scripts/check-setup.sh:10-44]()

### Output States
The hook emits one of three states based on the environment's health:

| State | Condition | Output |
| :--- | :--- | :--- |
| **Ready (Silent)** | `SETUP_COMPLETE=true` AND `ffmpeg` + `yt-dlp` found. | *No output* (Exit 0) [hooks/scripts/check-setup.sh:47-49]() |
| **Needs Install** | `ffmpeg` or `yt-dlp` missing. | Instructions to run `skills/watch/scripts/setup.py`. [hooks/scripts/check-setup.sh:52-53]() |
| **Partial Config** | Binaries found, but no API keys for Whisper. | Hint about adding `GROQ_API_KEY` to `.env`. [hooks/scripts/check-setup.sh:54-55]() |
| **Ready (Manual)** | Binaries found, API keys present, but `SETUP_COMPLETE` false. | "/watch: ready." [hooks/scripts/check-setup.sh:57]() |

Sources: [hooks/scripts/check-setup.sh:47-58]()

## Integration with Setup System

While the hook provides the *check*, the Python setup script provides the *remediation*. The hook specifically points users to the setup script when the environment is incomplete.

**Hook to Setup Orchestration**
```mermaid
sequenceDiagram
    participant C as "Claude Code"
    participant H as "check-setup.sh"
    participant S as "setup.py"
    participant E as ".env File"

    C->>H: "Trigger SessionStart"
    H->>E: "read_key(SETUP_COMPLETE)"
    alt "Dependencies missing"
        H-->>C: "Print 'Run setup.py'"
    else "Fully Configured"
        H-->>C: "Exit 0 (Silent)"
    end
    
    Note over C,S: "User runs setup manually if prompted"
    S->>E: "Write SETUP_COMPLETE=true"
```
Sources: [hooks/scripts/check-setup.sh:47-58]()

### Key Functions and Variables
- `read_key()`: A shell function in `check-setup.sh` that parses the `.env` file using `awk` to avoid the security risks of `source`-ing a file that might contain arbitrary code [hooks/scripts/check-setup.sh:19-35]().
- `CONFIG_FILE`: Defined as `$HOME/.config/watch/.env`, this is the source of truth for the hook [hooks/scripts/check-setup.sh:7]().
- `HAS_FFMPEG` / `HAS_YTDLP`: Variables populated via `command -v` to verify binary availability [hooks/scripts/check-setup.sh:37-40]().
- `SETUP_COMPLETE`: A marker variable used to determine if the user has already acknowledged the setup process [hooks/scripts/check-setup.sh:44]().

Sources: [hooks/scripts/check-setup.sh:1-58]()

---

# Page: Plugin & Skill Integration

# Plugin & Skill Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [skills/watch/SKILL.md](skills/watch/SKILL.md)

</details>



The `claude-video` repository is designed as a multi-surface integration that allows Claude to "see" and "hear" video content across different environments. By utilizing a unified core of Python scripts, the repository exposes the `/watch` command through four distinct integration layers: a **Claude Code plugin**, a **claude.ai skill**, **Codex**, and the **Agent Skills ecosystem**.

This architecture ensures that the core logic for video downloading, frame extraction, and transcription remains consistent, while the manifest files and entry points adapt to the specific requirements of each platform.

## Integration Architecture

The following diagram illustrates how the various integration surfaces interface with the core logic and how the LLM interacts with the resulting data.

### Surface-to-Code Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (LLM)"
        LLM["Claude (LLM)"]
        USR["User Prompt: /watch <url>"]
    end

    subgraph "Integration Surfaces"
        CC["Claude Code Plugin"]
        CAS["claude.ai Skill"]
        CP["Codex / Agent Skills"]
    end

    subgraph "Entry Points & Manifests"
        M1[".claude-plugin/plugin.json"]
        M2["SKILL.md"]
        M3[".codex-plugin/plugin.json"]
        M4[".agents/plugins/marketplace.json"]
    end

    subgraph "Code Entity Space (Core Logic)"
        WP["scripts/watch.py"]
        SP["scripts/setup.py"]
    end

    USR --> CC
    USR --> CAS
    USR --> CP

    CC --> M1
    CAS --> M2
    CP --> M3
    CP --> M4

    M2 -- "Step 0: setup.py --json" --> SP
    M2 -- "Step 2: watch.py" --> WP
    
    WP -- "Outputs Frame Paths" --> LLM
    LLM -- "tool_use: Read" --> LLM
```
**Sources:** [.claude-plugin/plugin.json:1-12](), [SKILL.md:1-11](), [.codex-plugin/plugin.json:1-24](), [SKILL.md:43-47](), [SKILL.md:113-125]().

---

## Supported Surfaces

### Claude Code Plugin
The Claude Code integration allows the `/watch` command to be used directly within the Claude Code CLI. Unlike older implementations, the command is now derived directly from the `SKILL.md` frontmatter (`name: watch` and `user-invocable: true`) rather than a separate command shim.

*   **Manifest:** `.claude-plugin/plugin.json` defines the plugin name, version, and capabilities [[.claude-plugin/plugin.json:1-12]()].
*   **Marketplace:** `.claude-plugin/marketplace.json` provides the listing information for the Claude Code registry.
*   **Command Definition:** The `/watch` command is automatically registered by the harness because of the `user-invocable: true` flag in the skill manifest [[SKILL.md:11-11]()].

For details, see [Claude Code Plugin](#4.1).

### claude.ai Skill (SKILL.md)
The `claude.ai` skill integration is the primary contract for the web-based Claude environment. It uses `SKILL.md` as a runtime instruction set that Claude reads to understand how to execute the video processing pipeline.

*   **Contract:** `SKILL.md` defines the `allowed-tools` (Bash, Read, AskUserQuestion) and the step-by-step execution flow [[SKILL.md:1-15]()].
*   **Path Resolution:** It uses a harness-agnostic `SKILL_DIR` resolution logic (replacing the Claude-Code-specific `CLAUDE_SKILL_DIR`) to find the absolute path of the scripts regardless of where the plugin is installed [[SKILL.md:18-37]()].
*   **Execution Flow:** Claude is instructed to perform a preflight check using `scripts/setup.py` before invoking `scripts/watch.py` [[SKILL.md:39-66]()].

For details, see [claude.ai Skill (SKILL.md contract)](#4.2).

### Codex & Agent Skills Plugin
This repository supports the Codex/generic-skills surface and the Agent Skills marketplace, allowing it to be used in agents that support the `npx skills add` ecosystem.

*   **Codex Manifest:** `.codex-plugin/plugin.json` contains extended metadata, including `capabilities` and `defaultPrompt` examples [[.codex-plugin/plugin.json:25-42]()].
*   **Agent Skills:** The `skills` key in the Codex manifest points the Agent Skills CLI to the self-contained skill folder [[.codex-plugin/plugin.json:24-24]()].
*   **Marketplace:** The `.agents/plugins/marketplace.json` file enables discovery in the agents marketplace [[.agents/plugins/marketplace.json:1-20]()].

For details, see [Codex & Agent Skills Plugin](#4.3).

---

## Cross-Surface Comparison

| Feature | Claude Code | claude.ai Skill | Codex / Agents |
| :--- | :--- | :--- | :--- |
| **Primary Manifest** | `.claude-plugin/plugin.json` | `SKILL.md` | `.codex-plugin/plugin.json` |
| **Invocable Via** | `/watch` | `/watch` | `/watch` |
| **Tooling Requirements** | Bash, Read | Bash, Read, AskUserQuestion | Bash, Read |
| **Path Resolution** | `SKILL_DIR` | `SKILL_DIR` | `SKILL_DIR` |
| **Setup Mechanism** | `scripts/setup.py` | `scripts/setup.py` | `scripts/setup.py` |

### Shared Execution Logic
Regardless of the surface, all integrations eventually converge on the same execution pattern:
1.  **Preflight:** Verify binaries (`ffmpeg`, `yt-dlp`) and API keys via `scripts/setup.py --json` or `--check` [[SKILL.md:43-66]()].
2.  **Orchestration:** Execute `scripts/watch.py` with the user-provided URL or path [[SKILL.md:113-125]()].
3.  **Consumption:** The LLM uses the `Read` tool to ingest the JPEGs generated in the temporary directory as specified in the output report [[SKILL.md:144-145]()].

**Sources:** [SKILL.md:1-150](), [.claude-plugin/plugin.json:1-12](), [.codex-plugin/plugin.json:1-43](), [.agents/plugins/marketplace.json:1-20]().

---

# Page: Claude Code Plugin

# Claude Code Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)

</details>



The Claude Code plugin surface allows the `claude-video` repository to be integrated directly into the Claude Code CLI as a first-class extension. This integration exposes the `/watch` slash command to the user, enabling the LLM to execute the video processing pipeline and interact with the resulting frames and transcripts within a terminal session. Unlike traditional plugins that might use a `commands/` directory for logic, this plugin derives its command capabilities directly from the `SKILL.md` manifest.

## Plugin Manifest and Marketplace

The plugin is defined by two primary JSON files located in the `.claude-plugin/` directory. These files provide the metadata necessary for Claude Code to identify, describe, and categorize the plugin.

### plugin.json
The `.claude-plugin/plugin.json` file serves as the core manifest for the `watch` plugin. It defines the identity and versioning of the tool.

| Field | Value | Description |
| :--- | :--- | :--- |
| `name` | `watch` | The internal identifier for the plugin [ .claude-plugin/plugin.json:2-2 ](). |
| `version` | `0.2.0` | Current semantic version [ .claude-plugin/plugin.json:3-3 ](). |
| `description` | `Let Claude watch a video...` | A detailed summary of the tool's capabilities (yt-dlp, ffmpeg, Whisper) [ .claude-plugin/plugin.json:4-4 ](). |
| `keywords` | `["video", "watch", ...]` | Search tags for plugin discovery [ .claude-plugin/plugin.json:11-11 ](). |

### marketplace.json
The `.claude-plugin/marketplace.json` file provides the structure for the plugin to be listed within a marketplace or registry. It maps the `watch` plugin name to its source directory and category.

*   **Source Mapping**: It points to the root directory (`./`) as the location of the plugin implementation [ .claude-plugin/marketplace.json:16-16 ]().
*   **Categorization**: It classifies the tool under the `productivity` category [ .claude-plugin/marketplace.json:17-17 ]().

**Sources:**
* [.claude-plugin/plugin.json:1-12]()
* [.claude-plugin/marketplace.json:1-21]()

## The /watch Slash Command

In this architecture, the `/watch` command is not defined in a separate `commands/` file. Instead, it is derived from the `SKILL.md` frontmatter. Claude Code parses `SKILL.md` and, seeing `name: watch` and `user-invocable: true`, automatically registers the `/watch` slash command in the CLI environment.

### Command Resolution Bridge
This diagram shows how the user's input in the terminal is routed through the plugin manifests to the skill definition.

```mermaid
graph TD
    User["User Input: '/watch [URL]'"] --> CC["Claude Code CLI"]
    CC --> MP[".claude-plugin/marketplace.json"]
    MP --> PJ[".claude-plugin/plugin.json"]
    PJ --> SkillMD["SKILL.md"]
    
    subgraph "Natural Language Space"
    User
    end

    subgraph "Code Entity Space"
    MP["marketplace.json"]
    PJ["plugin.json"]
    SkillMD["SKILL.md (name: watch)"]
    end
```
**Sources:**
* [.claude-plugin/marketplace.json:9-20]()
* [.claude-plugin/plugin.json:2-4]()

### Skill Execution Flow
This diagram details how the system orchestrates the transition from a command invocation to the actual system tools via the orchestrator script.

```mermaid
graph TD
    subgraph "Natural Language Intent"
    CMD["/watch command"]
    ARG["URL / Local Path"]
    end

    subgraph "Code Entity Space (Claude Code Tools)"
    SkillMD["SKILL.md"]
    WatchPy["scripts/watch.py"]
    Bash["Bash Tool"]
    Read["Read Tool"]
    end

    CMD --> SkillMD
    ARG --> SkillMD
    SkillMD -- "Invokes via Bash" --> WatchPy
    WatchPy -- "Generates frames" --> Bash
    SkillMD -- "Directs LLM to use" --> Read
```
**Sources:**
* [.claude-plugin/plugin.json:4-4]()
* [.claude-plugin/plugin.json:11-11]()

## Integration Summary

| Component | File Path | Role |
| :--- | :--- | :--- |
| **Manifest** | `.claude-plugin/plugin.json` | Defines plugin name, version (`0.2.0`), and metadata for the CLI [ .claude-plugin/plugin.json:1-12 ](). |
| **Listing** | `.claude-plugin/marketplace.json` | Defines how the plugin appears in the Claude Code marketplace [ .claude-plugin/marketplace.json:1-21 ](). |
| **Skill Definition** | `SKILL.md` | The runtime contract that defines the `/watch` command name and capabilities. |

**Sources:**
* [.claude-plugin/plugin.json:1-12]()
* [.claude-plugin/marketplace.json:1-21]()

---

# Page: claude.ai Skill (SKILL.md contract)

# claude.ai Skill (SKILL.md contract)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.skillignore](.skillignore)
- [skills/watch/.skillignore](skills/watch/.skillignore)
- [skills/watch/SKILL.md](skills/watch/SKILL.md)

</details>



The claude.ai skill surface allows the `claude-video` toolkit to be loaded directly into the claude.ai web interface or desktop application as a "Skill". Unlike the Claude Code plugin which uses a JSON manifest and slash-command shim, the claude.ai skill relies on `SKILL.md` as its runtime contract. This file defines the tools available to the LLM, the environment variables used for path resolution, and the step-by-step logic the LLM must follow to process video data.

## The SKILL.md Runtime Contract

`SKILL.md` serves as both the documentation and the system prompt for the Claude LLM when the skill is active. It specifies the "capabilities" of the skill and provides a strict protocol for video processing.

### Key Metadata and Tools
The file begins with a YAML frontmatter block that defines the skill's identity and permissions:
*   **Allowed Tools**: The skill is granted access to `Bash`, `Read`, and `AskUserQuestion` [skills/watch/SKILL.md:6-6]().
*   **User Invocable**: Set to `true`, allowing users to trigger the logic via natural language or the `/watch` command [skills/watch/SKILL.md:11-11]().

### Harness-Agnostic `SKILL_DIR` Resolution
Previously, the skill relied on a harness-specific `CLAUDE_SKILL_DIR` variable. The current contract uses a harness-agnostic resolution strategy. The LLM is instructed to set `SKILL_DIR` to the absolute path of the directory containing the `SKILL.md` file it just read [skills/watch/SKILL.md:18-21](). This ensures compatibility across Claude Code, Codex, and Agent Skills [skills/watch/SKILL.md:23-26]().

The LLM constructs absolute paths to the Python scripts using this variable:
*   `python3 "${SKILL_DIR}/scripts/setup.py" --json` [skills/watch/SKILL.md:46-46]()
*   `python3 "${SKILL_DIR}/scripts/watch.py" "<source>"` [skills/watch/SKILL.md:143-143]()

## Data Flow: From URL to Visual Perception

The skill implementation creates a bridge between the local filesystem (where frames are stored) and the LLM's vision capabilities.

### Skill Execution Pipeline
The following diagram illustrates how the LLM moves from a user request to "seeing" the video frames.

**Claude Skill Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Input: /watch <url>"]
        LLM["Claude LLM (with SKILL.md context)"]
    end

    subgraph "Code Entity Space"
        Setup["scripts/setup.py --check"]
        Watch["scripts/watch.py"]
        ReadTool["Read Tool (Built-in)"]
        FS["Local Filesystem (~/.config/watch/work/...)"]
    end

    User --> LLM
    LLM -- "Step 0: Verify Env" --> Setup
    Setup -- "Exit 0" --> LLM
    LLM -- "Step 2: Process Video" --> Watch
    Watch -- "Extracts JPEGs" --> FS
    Watch -- "Returns Markdown Report" --> LLM
    LLM -- "Step 3: Read Frame Paths" --> ReadTool
    ReadTool -- "Load Bytes" --> FS
    ReadTool -- "Render Image" --> LLM
    LLM -- "Step 4: Answer" --> User
```
Sources: [skills/watch/SKILL.md:16-16](), [skills/watch/SKILL.md:39-66](), [skills/watch/SKILL.md:143-156](), [skills/watch/SKILL.md:204-204]()

## Visual Processing via the Read Tool

A unique aspect of the claude.ai skill surface is how images are ingested. The `scripts/watch.py` orchestrator does not send image bytes directly to the LLM. Instead, it prints a list of file paths to extracted JPEG frames in a Markdown report.

1.  **Frame Extraction**: `ffmpeg` (via `scripts/frames.py`) saves frames to a temporary directory [skills/watch/SKILL.md:16-16]().
2.  **Path Reporting**: The orchestrator outputs these paths (e.g., `/tmp/watch_123/frame_0001.jpg`).
3.  **The Read Tool**: The LLM is instructed to use the `Read` tool on every frame path listed [skills/watch/SKILL.md:204-204]().
4.  **Multimodal Integration**: When the `Read` tool targets an image file, the claude.ai runtime renders the image directly into the LLM's context window, allowing it to "see" the frame alongside the transcript [skills/watch/SKILL.md:204-206]().

## Comparison: Skill vs. Claude Code Plugin

While both surfaces use the same underlying Python scripts, their integration points differ significantly.

| Feature | claude.ai Skill | Claude Code Plugin |
| :--- | :--- | :--- |
| **Manifest File** | `SKILL.md` [skills/watch/SKILL.md:1-12]() | `.claude-plugin/plugin.json` |
| **Path Resolution** | `${SKILL_DIR}` (derived) [skills/watch/SKILL.md:18-37]() | Relative to project root |
| **Visual Input** | `Read` tool on JPEG paths [skills/watch/SKILL.md:204-204]() | Automatic terminal image rendering |
| **Preflight** | Explicit `setup.py --check` in prompt [skills/watch/SKILL.md:39-66]() | `hooks/hooks.json` (SessionStart) |
| **Command Shim** | Defined in `SKILL.md` text [skills/watch/SKILL.md:14-16]() | `commands/watch.md` (legacy) |

## Packaging and Exclusions

The repository uses `.skillignore` files to ensure the skill bundle remains focused on runtime assets.

**Skill Packaging Logic**
```mermaid
graph LR
    subgraph "Source Repository"
        Root["Repo Root"]
        Scripts["skills/watch/scripts/"]
        Manifest["skills/watch/SKILL.md"]
        CC_Plugin[".claude-plugin/"]
        Tests["tests/"]
    end

    subgraph "Build Process"
        Scanner["Skill Scanner / Build Script"]
        Ignore[".skillignore"]
    end

    subgraph "watch.skill (Final Bundle)"
        S_MD["SKILL.md"]
        S_PY["scripts/*.py (Runtime)"]
    end

    Root --> Scanner
    CC_Plugin -- "Excluded" --> Ignore
    Tests -- "Excluded" --> Ignore
    Scanner -- "Filters via" --> Ignore
    Ignore --> S_MD
    Ignore --> S_PY
```
Sources: [.skillignore:1-33](), [skills/watch/.skillignore:1-3](), [skills/watch/SKILL.md:1-12]()

### Export Exclusions
The `.skillignore` file at the root prevents development artifacts like `.git/`, `tests/`, and `.claude-plugin/` from being included in the skill distribution [.skillignore:5-24](). A secondary `.skillignore` inside the `skills/watch/` directory specifically excludes the `build-skill.sh` script, as it is only needed for packaging and not for the skill's runtime execution [skills/watch/.skillignore:3-3]().

Sources:
- [skills/watch/SKILL.md:1-218]()
- [.skillignore:1-33]()
- [skills/watch/.skillignore:1-3]()

---

# Page: Codex & Agent Skills Plugin

# Codex & Agent Skills Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)

</details>



The Codex and Agent Skills integration allows `claude-video` to function within the Codex (generic-skills) ecosystem and the broader Agent marketplace. Unlike the Claude Code marketplace or the packaged `.skill` format for the web interface, these integrations rely on a specific directory structure and manifest files to register the `/watch` command for automated agents and developer tools.

## Overview and Purpose

The Codex integration is designed for environments that support generic skills via local directory scanning and the `npx skills` CLI. It enables the same Python-based video processing pipeline used in other surfaces but targets a specific installation path and metadata format.

### Key Differences from Claude Code
| Feature | Claude Code | Codex / Agent Skills |
| :--- | :--- | :--- |
| **Manifest** | `.claude-plugin/plugin.json` | `.codex-plugin/plugin.json` |
| **Marketplace Listing** | `.claude-plugin/marketplace.json` | `.agents/plugins/marketplace.json` |
| **Skill Pointer** | Implicit (repo root) | Explicit (`"skills": "./skills/"`) |
| **Installation** | `/plugin install` | `npx skills add <url>` |

Sources: [.codex-plugin/plugin.json:1-43](), [.agents/plugins/marketplace.json:1-20]()

## Manifest Structure

The Codex integration is defined by `.codex-plugin/plugin.json`. Unlike earlier iterations, this manifest now contains rich metadata including branding, capabilities, and a pointer to the skills directory.

### Plugin Manifest (`.codex-plugin/plugin.json`)
The manifest identifies the plugin and its capabilities to the Codex runtime:
*   **`skills`**: Points the Agent Skills CLI at the self-contained `./skills/` folder [[.codex-plugin/plugin.json:24-24]]().
*   **`interface`**: Defines the user-facing metadata, including `displayName`, `shortDescription`, and `capabilities` like `Interactive` and `Read` [[.codex-plugin/plugin.json:25-34]]().
*   **`defaultPrompt`**: Provides example usage for the agent, such as `/watch <url> summarize this` [[.codex-plugin/plugin.json:36-40]]().

### Marketplace Listing (`.agents/plugins/marketplace.json`)
This file enables the plugin to be discovered in agent-based marketplaces. It defines the source as a git repository and sets the installation policy to `AVAILABLE` with `ON_INSTALL` authentication [[.agents/plugins/marketplace.json:9-16]]().

Sources: [.codex-plugin/plugin.json:1-43](), [.agents/plugins/marketplace.json:1-20]()

## Installation and Data Flow

The Codex surface follows a "skill-add" model. The `npx skills` CLI tool uses the manifest to resolve where the logic resides and how to install it.

### Installation Procedure
To install the plugin via the Agent Skills CLI:
```bash
npx skills add https://github.com/bradautomates/claude-video
```
This command parses the `.codex-plugin/plugin.json` file, identifies the `./skills/` directory [[.codex-plugin/plugin.json:24-24]](), and registers the `watch` skill.

### Integration Architecture
The following diagram illustrates how the Codex/Agent host interacts with the `claude-video` codebase.

**Codex/Agent Skill Discovery and Execution Flow**
```mermaid
graph TD
    subgraph "Host Environment"
        "Agent_Runtime"["Agent/Codex Runtime"]
        "Skills_CLI"["npx skills add"]
    end

    subgraph "claude-video Repository"
        "Codex_Manifest"[".codex-plugin/plugin.json"]
        "Marketplace_JSON"[".agents/plugins/marketplace.json"]
        "Skills_Dir"["./skills/watch/"]
        "Watch_Script"["skills/watch/scripts/watch.py"]
    end

    "Skills_CLI" -- "Reads Manifest" --> "Codex_Manifest"
    "Codex_Manifest" -- "Points to" --> "Skills_Dir"
    "Agent_Runtime" -- "Invokes /watch" --> "Watch_Script"
    "Watch_Script" -- "Returns Markdown" --> "Agent_Runtime"
    "Marketplace_JSON" -- "Defines Source" --> "Skills_CLI"
```
Sources: [.codex-plugin/plugin.json:24-28](), [.agents/plugins/marketplace.json:8-12]()

## Entity Mapping: Natural Language to Code Symbols

This diagram bridges the gap between the conceptual "Skill" and the specific code entities defined in the manifests.

**Natural Language Space to Code Entity Space**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        "Skill_Identity"["Skill Identity"]
        "Skill_Location"["Skill Source Folder"]
        "Capabilities"["Agent Capabilities"]
        "Marketplace_Entry"["Marketplace Entry"]
    end

    subgraph "Code Entities"
        "Name_Field"["plugin.json: name"]
        "Skills_Key"["plugin.json: skills"]
        "Cap_Array"["plugin.json: capabilities"]
        "Source_URL"["marketplace.json: url"]
    end

    "Skill_Identity" <--> "Name_Field"
    "Skill_Location" <--> "Skills_Key"
    "Capabilities" <--> "Cap_Array"
    "Marketplace_Entry" <--> "Source_URL"
```
Sources: [.codex-plugin/plugin.json:2-24](), [.codex-plugin/plugin.json:31-34](), [.agents/plugins/marketplace.json:11-11]()

## Relationship to the Processing Pipeline

Once the host discovers the plugin via the manifest, the execution flow converges with the standard `claude-video` pipeline:

1.  **Command Invocation**: The agent issues a command based on the `defaultPrompt` examples [[.codex-plugin/plugin.json:36-40]]().
2.  **Skill Resolution**: The host looks at the `skills` key in the manifest to find the executable scripts [[.codex-plugin/plugin.json:24-24]]().
3.  **Orchestration**: The `watch.py` script manages the video download, frame extraction, and transcription, eventually returning a Markdown report to the agent.

Sources: [.codex-plugin/plugin.json:24-40](), [.agents/plugins/marketplace.json:1-20]()

---

# Page: Build, Packaging, Release & Development

# Build, Packaging, Release & Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [dev-sync.sh](dev-sync.sh)
- [skills/watch/scripts/build-skill.sh](skills/watch/scripts/build-skill.sh)

</details>



The `claude-video` repository is designed to be distributed as a single, portable `.skill` file for use on **claude.ai**, while simultaneously supporting direct installation for **Claude Code** and **Codex**. This multi-surface distribution is achieved through a specialized build script, automated GitHub Actions, and developer tooling for local synchronization.

## Packaging Strategy

The primary distributable is `dist/watch.skill`, which is a ZIP archive containing the runtime environment required for Claude to execute the `/watch` command. Because the **claude.ai** platform enforces a strict **200-file limit** for skill uploads, the build process must prune development assets while preserving the `SKILL.md` manifest and the `scripts/` directory.

### Natural Language to Code Entity Map: Packaging

| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Skill Manifest** | `SKILL.md` | The runtime contract loaded by claude.ai. |
| **Packaging Logic** | `skills/watch/scripts/build-skill.sh` | Orchestrates the archival and validation of the bundle. |
| **Build Artifact** | `dist/watch.skill` | The final ZIP file uploaded to the Claude Skill UI. |
| **Local Sync** | `dev-sync.sh` | Mirrors the working tree to the local Claude Code plugin cache. |

```mermaid
graph TD
    subgraph "Source Space"
        A["Git Repository"] --> B["skills/watch/scripts/"]
        A --> C["SKILL.md"]
        A --> D["tests/"]
        A --> E[".claude-plugin/"]
    end

    subgraph "Build Process (build-skill.sh)"
        F["git archive --prefix=watch/ HEAD:skills/watch"]
        H["Validation (200-file cap & SKILL.md check)"]
    end

    A -- "Clean Tree Check" --> F
    F --> H
    H --> I["dist/watch.skill"]

    Sources: [skills/watch/scripts/build-skill.sh:5-8](), [skills/watch/scripts/build-skill.sh:14-17](), [skills/watch/scripts/build-skill.sh:21-21]()
```

Sources: [skills/watch/scripts/build-skill.sh:5-8](), [skills/watch/scripts/build-skill.sh:21-21](), [skills/watch/scripts/build-skill.sh:38-39]()

## Automation & Release

Releases are triggered by pushing a version tag (e.g., `v1.0.0`) to the repository. This triggers a CI workflow that builds the `.skill` artifact and attaches it to a GitHub Release.

### Natural Language to Code Entity Map: Release Pipeline

| System Name | Code Entity | Description |
| :--- | :--- | :--- |
| **Release Workflow** | `.github/workflows/release.yml` | GitHub Action that automates the build and upload. |
| **Tag Trigger** | `on: push: tags: - "v*"` | Filter that initiates the release process. |
| **Artifact Builder** | `bash skills/watch/scripts/build-skill.sh` | The step within CI that generates the distributable. |
| **Uploader** | `softprops/action-gh-release@v2` | The action used to create the release and attach the asset. |

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub Actions (release.yml)
    participant Build as build-skill.sh
    participant Rel as GitHub Release

    Dev->>GH: git push origin v1.2.3
    Note over GH: Triggered by tags "v*"
    GH->>GH: actions/checkout@v4
    GH->>Build: Execute build-skill.sh
    Build-->>GH: dist/watch.skill
    GH->>Rel: Create Release & Upload dist/watch.skill
    Note over Rel: softprops/action-gh-release
```

Sources: [.github/workflows/release.yml:3-6](), [.github/workflows/release.yml:20-23](), [.github/workflows/release.yml:25-28]()

---

## Child Pages

### [Skill Build Script: build-skill.sh](#5.1)
Detailed breakdown of the packaging logic in `skills/watch/scripts/build-skill.sh`. This script ensures a clean working tree, uses `git archive` with a `watch/` prefix to scope the bundle, and enforces the 200-file limit and `SKILL.md` presence required by the claude.ai platform.
- For details, see **[Skill Build Script: build-skill.sh](#5.1)**.

### [CI/CD: GitHub Actions Release Workflow](#5.2)
Walkthrough of the `.github/workflows/release.yml` file. Covers the permissions required for writing release content, the environment setup on `ubuntu-latest`, and the automated attachment of `dist/watch.skill` to GitHub releases.
- For details, see **[CI/CD: GitHub Actions Release Workflow](#5.2)**.

### [Testing Suite](#5.3)
Overview of the `pytest` suite in `tests/`. Covers the use of `ffmpeg`-synthesized video fixtures in `conftest.py` and the "no-network" design principle for reliable local and CI testing.
- For details, see **[Testing Suite](#5.3)**.

### [Developer Tooling: dev-sync.sh](#5.4)
Explains how `dev-sync.sh` allows developers to mirror their local changes directly into the Claude Code plugin cache (resolved from `~/.claude/plugins/installed_plugins.json`). This enables rapid iteration without needing to publish formal releases.
- For details, see **[Developer Tooling: dev-sync.sh](#5.4)**.

Sources: [skills/watch/scripts/build-skill.sh:14-17](), [skills/watch/scripts/build-skill.sh:26-30](), [.github/workflows/release.yml:8-13](), [dev-sync.sh:3-8](), [dev-sync.sh:19-19](), [dev-sync.sh:70-85]()

---

# Page: Skill Build Script: build-skill.sh

# Skill Build Script: build-skill.sh

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.skillignore](.skillignore)
- [skills/watch/.skillignore](skills/watch/.skillignore)
- [skills/watch/scripts/build-skill.sh](skills/watch/scripts/build-skill.sh)

</details>



The `skills/watch/scripts/build-skill.sh` script is the primary utility for packaging the `claude-video` repository into a `.skill` file compatible with the claude.ai web interface. It ensures the bundle adheres to Anthropic's technical constraints, specifically the 200-file limit, while maintaining a single canonical source for multiple integration surfaces.

## Build Process Overview

The build process transforms the local development environment into a production-ready artifact named `dist/watch.skill`. This artifact is a ZIP archive containing a specific directory structure and a subset of the repository's files. Unlike earlier versions, the current implementation archives the `skills/watch` subtree directly to maintain a lean bundle [skills/watch/scripts/build-skill.sh:5-8]().

### Workflow Logic
The script follows a linear execution path to ensure artifact integrity:

1.  **State Validation**: Verifies the git working tree is clean to prevent uncommitted or "dirty" code from entering the build [skills/watch/scripts/build-skill.sh:14-17]().
2.  **Archive Generation**: Uses `git archive` to create a ZIP from the `HEAD:skills/watch` tree, applying a `watch/` prefix to all contents [skills/watch/scripts/build-skill.sh:21-21]().
3.  **Constraint Enforcement**: Validates the file count and the presence of the `SKILL.md` manifest [skills/watch/scripts/build-skill.sh:26-36]().

### Data Flow: From Source to .skill
The following diagram illustrates how files move from the repository into the final ZIP structure. By targeting the `skills/watch` subdirectory, the script automatically excludes repository-level metadata like `.claude-plugin/` or `hooks/` that are not needed for the web skill [skills/watch/scripts/build-skill.sh:5-8]().

**Build Data Flow**
```mermaid
graph TD
    subgraph "Repository Root"
        subgraph "skills/watch/ (Target)"
            SW_SCRIPTS["scripts/"]
            SW_MANIFEST["SKILL.md"]
        end
        CC_META[".claude-plugin/"]
        HOOKS["hooks/"]
        DEV_DOCS["tests/"]
    end

    subgraph "git archive process"
        GA["git archive --prefix=watch/ HEAD:skills/watch"]
    end

    subgraph "Validation Phase"
        COUNT["File Count Check (200 limit)"]
        MANIFEST["SKILL.md Presence Check"]
    end

    SW_SCRIPTS --> GA
    SW_MANIFEST --> GA
    CC_META -. "Excluded by Subtree Target" .-> GA
    HOOKS -. "Excluded by Subtree Target" .-> GA
    DEV_DOCS -. "Excluded by Subtree Target" .-> GA
    
    GA -->|"Initial watch.skill"| COUNT
    COUNT --> MANIFEST
    MANIFEST -->|"Final Artifact"| OUT["dist/watch.skill"]
```
Sources: [skills/watch/scripts/build-skill.sh:5-30](), [.skillignore:17-33]()

## Implementation Details

### Git-Based Archiving
The script leverages `git archive` rather than standard `zip` commands to ensure that only tracked files are included. The command `git archive --format=zip --prefix=watch/ --output="$OUT" HEAD:skills/watch` isolates the runtime code from the rest of the development repository [skills/watch/scripts/build-skill.sh:21-21]().

### The Multi-Surface Strategy
A key complexity handled by this script is the shared nature of the repository. While the root directory contains metadata for Claude Code and Codex (e.g., `.claude-plugin/`, `.codex-plugin/`), the claude.ai Skill interface requires a lean bundle. By archiving only the `skills/watch` subdirectory, the script avoids the need for complex `zip -d` stripping operations used in previous iterations [skills/watch/scripts/build-skill.sh:5-8]().

### Manifest and Constraint Validation
After the archive is created, the script performs two critical safety checks:
1.  **File Count**: It parses the output of `unzip -l` to ensure the total file count does not exceed the 200-file limit imposed by the claude.ai platform [skills/watch/scripts/build-skill.sh:23-30]().
2.  **Manifest Check**: It verifies that exactly one `SKILL.md` exists in the archive [skills/watch/scripts/build-skill.sh:32-36](). This file serves as the "runtime contract" for the skill integration.

**Entity Association: Script Logic to Constraints**
```mermaid
graph LR
    subgraph "build-skill.sh Logic"
        CMD_ARCHIVE["git archive HEAD:skills/watch"]
        CMD_COUNT["unzip -l | awk"]
        CMD_GREP["grep -c SKILL.md"]
    end

    subgraph "System Constraints"
        C1["Anthropic 200-file limit"]
        C2["claude.ai Skill Contract"]
        C3["Clean Build Requirement"]
    end

    CMD_ARCHIVE --> C3
    CMD_COUNT --> C1
    CMD_GREP --> C2
```
Sources: [skills/watch/scripts/build-skill.sh:14-36](), [.skillignore:1-33]()

## File Filtering Summary

| Category | Files/Directories | Treatment | Reason |
| :--- | :--- | :--- | :--- |
| **Runtime** | `skills/watch/scripts/`, `skills/watch/SKILL.md` | **Included** | Essential for execution and manifest definition [skills/watch/scripts/build-skill.sh:21-21](). |
| **Claude Code** | `.claude-plugin/`, `hooks/` | **Excluded** | Only needed for Claude Code CLI integration, not web skills [.skillignore:19-20](). |
| **Development** | `tests/`, `README.md` | **Excluded** | Kept out of the skill bundle to minimize size and file count [.skillignore:24-25](). |
| **Build Artifacts** | `dist/`, `*.log` | **Excluded** | Prevents recursive inclusion of build outputs [.skillignore:9-14](). |

Sources: [skills/watch/scripts/build-skill.sh:21-21](), [.skillignore:1-33]()

---

# Page: CI/CD: GitHub Actions Release Workflow

# CI/CD: GitHub Actions Release Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



The `claude-video` repository utilizes GitHub Actions to automate the packaging and distribution of the `/watch` tool. This workflow ensures that every versioned release includes a validated `.skill` artifact compatible with the `claude.ai` interface, while maintaining the integrity of the codebase by enforcing build-time constraints and repository-to-artifact mapping.

## Workflow Trigger and Permissions

The release pipeline is defined in [.github/workflows/release.yml](). It is designed to trigger exclusively when a new version tag (matching the pattern `v*`) is pushed to the repository [.github/workflows/release.yml:3-6]().

To allow the workflow to create releases and upload binary assets, it requires explicit write permissions for repository contents [.github/workflows/release.yml:8-9]().

### Trigger Mechanism
| Component | Configuration |
| :--- | :--- |
| **Event** | `push` |
| **Filter** | `tags: ["v*"]` |
| **Runner** | `ubuntu-latest` |

**Sources:**
- [.github/workflows/release.yml:3-13]()

## Execution Pipeline

The `build-and-release` job follows a linear execution path from source checkout to artifact deployment.

### 1. Source Acquisition
The workflow uses `actions/checkout@v4` with `fetch-depth: 0` [.github/workflows/release.yml:15-18](). This full clone is necessary because the underlying build script, `skills/watch/scripts/build-skill.sh`, performs `git` operations (such as `git archive` and `git diff`) to generate the artifact.

### 2. Artifact Generation
The workflow invokes the shell script `skills/watch/scripts/build-skill.sh` [.github/workflows/release.yml:22](). This script is responsible for:
- **Cleanliness Check**: Ensuring no uncommitted changes exist.
- **Packaging**: Using `git archive` to create a zip file with a `watch/` prefix.
- **Surface Optimization**: Removing Claude Code-specific directories (`hooks/`, `commands/`, `.claude-plugin/`) from the `.skill` bundle to stay under the 200-file limit.
- **Validation**: Verifying that exactly one `SKILL.md` exists and the file count is within limits.
- **Artifact Verification**: The workflow explicitly tests for the existence of `dist/watch.skill` before proceeding [.github/workflows/release.yml:23]().

### 3. GitHub Release Creation
Upon successful build, the `softprops/action-gh-release@v2` action is called [.github/workflows/release.yml:26](). It performs the following:
- Creates a new GitHub Release corresponding to the pushed tag.
- Automatically generates release notes based on commit history [.github/workflows/release.yml:29]().
- Attaches the `dist/watch.skill` file as a binary asset [.github/workflows/release.yml:28]().

**Sources:**
- [.github/workflows/release.yml:15-31]()

## Version Synchronization

The repository maintains strict version synchronization across multiple integration manifests. When a tag is pushed, the version in the following files must align:
1. **`SKILL.md`**: Frontmatter version used by `claude.ai`.
2. **`.claude-plugin/plugin.json`**: Manifest used by Claude Code.
3. **`.codex-plugin/plugin.json`**: Manifest used by Codex and Agent Skills.

The `.gitattributes` file ensures that non-runtime files, such as CI configurations and development tools, are excluded from the `git archive` output used during the build process [.gitattributes:1-40]().

**Sources:**
- [.gitattributes:1-40]()
- [.github/workflows/release.yml:4-6]()

## Implementation Flow

The following diagram illustrates the transition from the GitHub Actions YAML environment to the execution of local shell scripts and the final generation of the release asset.

### Release Automation Logic
```mermaid
graph TD
    subgraph "GitHub Actions Space"
        ["Push Tag (v*)"] --> ["release.yml"]
        ["release.yml"] --> ["actions/checkout@v4"]
        ["actions/checkout@v4"] --> ["Run build-skill.sh"]
        ["Run build-skill.sh"] --> ["softprops/action-gh-release@v2"]
    end

    subgraph "Code Entity Space"
        ["Run build-skill.sh"] -- "Executes" --> ["skills/watch/scripts/build-skill.sh"]
        ["skills/watch/scripts/build-skill.sh"] -- "Calls" --> ["git archive"]
        ["skills/watch/scripts/build-skill.sh"] -- "Refers to" --> [".gitattributes"]
        ["skills/watch/scripts/build-skill.sh"] -- "Produces" --> ["dist/watch.skill"]
        ["dist/watch.skill"] -- "Uploaded by" --> ["softprops/action-gh-release@v2"]
    end
```
**Sources:**
- [.github/workflows/release.yml:1-31]()
- [.gitattributes:1-40]()

## Data Transformation and Packaging

The workflow bridges the gap between the development repository and the distributable `.skill` format. The `.gitattributes` file plays a critical role by marking development-only files with `export-ignore`, preventing them from being included in the final bundle [.gitattributes:7-40]().

### Packaging Pipeline Diagram
```mermaid
graph LR
    subgraph "Source: git HEAD"
        ["Repository Root"]
        ["SKILL.md"]
        ["scripts/"]
        ["tests/"]
        [".github/"]
    end

    subgraph "Processing: git archive & .gitattributes"
        ["Filter: export-ignore"]
        ["Prefix: watch/"]
    end

    subgraph "Output: dist/watch.skill"
        ["watch/SKILL.md"]
        ["watch/scripts/*.py"]
        ["Excluded: tests/"]
        ["Excluded: .github/"]
    end

    ["Repository Root"] --> ["Filter: export-ignore"]
    ["Filter: export-ignore"] --> ["Prefix: watch/"]
    ["Prefix: watch/"] --> ["watch/SKILL.md"]
    ["Prefix: watch/"] --> ["watch/scripts/*.py"]
```

**Sources:**
- [.gitattributes:7-40]()
- [.github/workflows/release.yml:20-23]()

---

# Page: Testing Suite

# Testing Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conftest.py](tests/conftest.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_dedup.py](tests/test_dedup.py)
- [tests/test_download.py](tests/test_download.py)
- [tests/test_fixtures.py](tests/test_fixtures.py)
- [tests/test_frames.py](tests/test_frames.py)
- [tests/test_setup.py](tests/test_setup.py)
- [tests/test_timestamps.py](tests/test_timestamps.py)
- [tests/test_watch.py](tests/test_watch.py)
- [tests/test_whisper.py](tests/test_whisper.py)

</details>



The `claude-video` testing suite is built using `pytest` and is designed to ensure the reliability of video processing, frame extraction, transcription logic, and configuration management without requiring an active internet connection or external API access.

## Design Principles

The testing suite follows two primary design principles:
1.  **No-Network Design**: Tests are designed to run in isolation. Network-dependent components like `yt-dlp` or Whisper API calls are either stubbed or tested via argument construction analysis [tests/test_download.py:24-38](), [tests/test_whisper.py:128-131]().
2.  **Synthetic Media**: Instead of bundling heavy video files, the suite uses `ffmpeg` to synthesize small, mathematically predictable video and audio clips at runtime [tests/conftest.py:27-54](), [tests/test_whisper.py:71-82]().

## Test Infrastructure (conftest.py)

The `conftest.py` file provides shared fixtures that generate video clips with specific properties to test different extraction engines.

| Fixture | Implementation Details | Purpose |
| :--- | :--- | :--- |
| `cut_clip` | 14 visually distinct color segments (red, green, blue, etc.) with forced keyframes at every boundary [tests/conftest.py:15-18](), [tests/conftest.py:52-52](). | Tests scene-change detection and keyframe extraction [tests/test_frames.py:9-16](). |
| `static_clip` | A single solid blue color for 3 seconds with a very high GOP (Group of Pictures) [tests/conftest.py:57-69](). | Triggers uniform fallback engines and tests frame de-duplication [tests/test_frames.py:30-36](). |

### Synthetic Media Generation
The following diagram illustrates how `conftest.py` bridges the natural language requirement for "test videos" into code entities using `ffmpeg`.

**Media Synthesis Flow**
```mermaid
graph TD
    subgraph "conftest.py"
        A["pytest.fixture: cut_clip"] --> B["build_cut_clip()"]
        C["pytest.fixture: static_clip"] --> D["build_static_clip()"]
        
        B --> E["lavfi color filters"]
        B --> F["-force_key_frames expr"]
        D --> G["lavfi color=c=blue"]
    end
    
    subgraph "External Process"
        E & F & G --> H["/usr/bin/ffmpeg"]
        H --> I[".mp4 Files in tmp_path"]
    end
    
    I --> J["test_frames.py"]
    I --> K["test_watch.py"]
```
Sources: [tests/conftest.py:27-83](), [tests/test_frames.py:9-16]()

## Core Test Modules

### Frame Extraction & De-duplication (`test_frames.py`, `test_dedup.py`)
These modules verify the logic in `skills/watch/scripts/frames.py`.
*   **Engine Selection**: Ensures `extract_keyframes` correctly identifies `keyframe` engines vs. `uniform` fallbacks [tests/test_frames.py:9-36]().
*   **Sampling Logic**: Verifies that when a cap is reached, frames are sampled evenly across the *entire* duration rather than just the beginning [tests/test_frames.py:47-62]().
*   **Perceptual De-duplication**: Tests `_frame_delta` (mean absolute per-pixel difference) [tests/test_dedup.py:11-20]() and `_dedupe_by_deltas` to ensure identical or near-identical frames are collapsed [tests/test_dedup.py:42-50]().

### Transcription & Whisper (`test_whisper.py`, `test_dedup.py`)
Tests the logic in `skills/watch/scripts/whisper.py` for handling long audio.
*   **Chunk Planning**: `TestPlanChunks` verifies that audio files exceeding the size limit (e.g., 24MB) are split into contiguous segments [tests/test_whisper.py:16-50]().
*   **Timestamp Stitching**: `TestShiftSegments` ensures that segments from later chunks have their timestamps correctly offset by the chunk's start time [tests/test_whisper.py:52-69]().
*   **Failure Recovery**: `test_keeps_successful_chunks_when_one_fails` ensures that a single failed API call doesn't discard successful transcriptions from other chunks [tests/test_whisper.py:138-149]().

### Orchestration & Routing (`test_watch.py`)
Tests the high-level routing in `watch.py` by invoking it as a subprocess.
*   **Detail Levels**: Confirms `--detail efficient` uses the keyframe engine while `balanced` uses the scene engine [tests/test_watch.py:25-34]().
*   **Transcript Mode**: Verifies that `--detail transcript` skips visual frame extraction entirely [tests/test_watch.py:42-46]().
*   **Timestamp Cues**: Ensures that passing `--timestamps` adds specific frames to the output without clobbering the standard detail frames [tests/test_watch.py:59-63]().

### Environment & Setup (`test_setup.py`, `test_config.py`)
*   **Preflight States**: `test_setup.py` simulates various `.env` states (missing keys, setup complete) to verify the `setup.py --check` exit codes [tests/test_setup.py:46-80]().
*   **Config Resolution**: `test_config.py` ensures that `WATCH_DETAIL` environment variables are correctly prioritized or defaulted [tests/test_config.py:7-23]().

## Integration Mapping

The following diagram maps the test modules to the specific scripts they exercise in the `skills/watch/scripts/` directory.

**Test to Script Mapping**
```mermaid
graph LR
    subgraph "Test Suite (tests/)"
        T_WATCH["test_watch.py"]
        T_FRAMES["test_frames.py"]
        T_DEDUP["test_dedup.py"]
        T_WHISPER["test_whisper.py"]
        T_SETUP["test_setup.py"]
        T_DL["test_download.py"]
    end

    subgraph "Production Scripts (skills/watch/scripts/)"
        S_WATCH["watch.py"]
        S_FRAMES["frames.py"]
        S_WHISPER["whisper.py"]
        S_SETUP["setup.py"]
        S_DL["download.py"]
    end

    T_WATCH -- "subprocess run" --> S_WATCH
    T_FRAMES -- "import" --> S_FRAMES
    T_DEDUP -- "logic test" --> S_FRAMES
    T_WHISPER -- "import" --> S_WHISPER
    T_SETUP -- "subprocess --json" --> S_SETUP
    T_DL -- "argv check" --> S_DL
```
Sources: [tests/test_watch.py:9-22](), [tests/test_frames.py:6-6](), [tests/test_whisper.py:10-10](), [tests/test_setup.py:10-28](), [tests/test_download.py:19-19]()

## Running Tests Locally

To run the full suite, ensure you have `pytest` installed and `ffmpeg`/`ffprobe` available in your PATH.

```bash
# From the repository root
pytest tests/
```

The suite will automatically:
1.  Synthesize the required `.mp4` and `.mp3` files in a temporary directory [tests/conftest.py:72-83]().
2.  Execute unit tests for individual functions.
3.  Execute integration tests by running the scripts via `sys.executable` [tests/test_watch.py:17-20]().

Sources: [tests/test_watch.py:1-85](), [tests/test_dedup.py:1-162](), [tests/test_whisper.py:1-157](), [tests/conftest.py:1-83](), [tests/test_config.py:1-37](), [tests/test_download.py:1-64](), [tests/test_fixtures.py:1-24](), [tests/test_frames.py:1-70](), [tests/test_setup.py:1-80](), [tests/test_timestamps.py:1-87]()

---

# Page: Developer Tooling: dev-sync.sh

# Developer Tooling: dev-sync.sh

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [dev-sync.sh](dev-sync.sh)

</details>



The `dev-sync.sh` script is a utility designed to facilitate local development of the `claude-video` plugin by mirroring the current working tree directly into the Claude Code plugin cache [dev-sync.sh:3-4](). This allows developers to test changes in real-time within the Claude Code environment without needing to build a `.skill` bundle or publish a formal release [dev-sync.sh:4]().

### Purpose and Scope

When a plugin is installed in Claude Code, it is stored in a versioned cache directory. Manually locating and updating these files during development is error-prone. `dev-sync.sh` automates this by:
1.  **Resolving the active install path** from Claude Code's internal metadata [dev-sync.sh:6]().
2.  **Filtering source files** to ensure only relevant runtime files are synced, excluding development artifacts like virtual environments and test suites [dev-sync.sh:70-82]().
3.  **Preserving runtime state** within the plugin cache to avoid breaking active sessions [dev-sync.sh:71]().

---

### Install Path Resolution

The script dynamically determines where Claude Code has installed the `watch@claude-video` plugin by parsing the `installed_plugins.json` file located in the user's home directory [dev-sync.sh:18-19]().

#### Resolution Logic
The script uses an embedded Python block to parse the JSON manifest [dev-sync.sh:40-53](). It searches for the `installPath` associated with the `watch@claude-video` key [dev-sync.sh:18, 43-44](). If multiple versions or records exist, it prioritizes the path that currently exists on the filesystem [dev-sync.sh:47-49]().

**Data Flow: Path Discovery**

| Step | Action | Entity/File |
| :--- | :--- | :--- |
| 1 | Locate Manifest | `~/.claude/plugins/installed_plugins.json` [dev-sync.sh:19]() |
| 2 | Filter by Key | Find records for `watch@claude-video` [dev-sync.sh:18, 44]() |
| 3 | Validate Path | Check `os.path.isdir(p)` for each `installPath` [dev-sync.sh:48]() |
| 4 | Output Path | Return the first valid directory found [dev-sync.sh:49]() |

#### Overrides
The automatic resolution can be bypassed in two ways:
1.  **Command Line Argument**: Passing a path as the first argument (e.g., `./dev-sync.sh /custom/path`) [dev-sync.sh:13, 27]().
2.  **Environment Variable**: Setting `WATCH_INSTALL_PATH` before execution [dev-sync.sh:33]().

**Sources:** [dev-sync.sh:6-8](), [dev-sync.sh:18-19](), [dev-sync.sh:31-64]()

---

### Synchronization Mechanism

The script utilizes `rsync` to perform the mirroring operation [dev-sync.sh:72](). 

#### Exclusions
To maintain a clean installation and prevent syncing unnecessary bloat or sensitive local data, the script defines a strict exclusion list [dev-sync.sh:73-84]():
*   **Dev Artifacts**: `.git/`, `.venv/`, `.pytest_cache/`, `tests/`, `dist/`.
*   **Python Bytecode**: `__pycache__/`, `*.pyc`.
*   **OS Metadata**: `.DS_Store`.
*   **Documentation**: `docs/`, `V2_*.md`.
*   **The Script Itself**: `dev-sync.sh`.

#### Preservation of Runtime State
Crucially, the script does **not** use the `--delete` flag [dev-sync.sh:71](). This is intentional to protect the `.in_use/` directory within the plugin cache, which Claude Code uses to manage active process state and temporary session data [dev-sync.sh:71, 79]().

#### Dry Run Mode
Users can pass the `--dry-run` flag to preview changes. This invokes `rsync` with `--dry-run` and `--itemize-changes`, allowing developers to see exactly which files would be updated or added without modifying the destination [dev-sync.sh:21, 25, 72]().

**Sources:** [dev-sync.sh:25](), [dev-sync.sh:70-85]()

---

### Code-to-System Mapping

The following diagrams illustrate how the `dev-sync.sh` script interacts with the local filesystem and the Claude Code environment.

#### Logic Flow: dev-sync.sh Execution
This diagram maps the script's procedural logic to the specific variables and files it manipulates.

```mermaid
graph TD
    Start["Start ./dev-sync.sh"] --> ArgCheck{"Check Arguments"}
    ArgCheck -- "--dry-run" --> SetDryRun["Set DRY_RUN=(--dry-run --itemize-changes)"]
    ArgCheck -- "Path Arg" --> SetDest["Set DEST=$arg"]
    
    SetDryRun --> PathResolve{"DEST is empty?"}
    SetDest --> PathResolve
    
    PathResolve -- "Yes" --> EnvCheck{"WATCH_INSTALL_PATH set?"}
    EnvCheck -- "No" --> ReadJSON["Read ~/.claude/plugins/installed_plugins.json"]
    ReadJSON --> PythonParse["Python: Filter by PLUGIN_KEY"]
    PythonParse --> FinalDest["Set DEST from JSON"]
    
    PathResolve -- "No" --> Sync["rsync -a source/ $DEST/"]
    FinalDest --> Sync
    
    subgraph "rsync Exclusions"
        direction TB
        E1[".git/"]
        E2[".venv/"]
        E3[".in_use/"]
    end
    Sync -.-> E1
```
**Sources:** [dev-sync.sh:15-87]()

#### Entity Mapping: Filesystem and Variables
This diagram bridges the script's internal variables to the physical files and directories they represent.

```mermaid
graph LR
    subgraph "Local Working Tree"
        ROOT["REPO_ROOT"]
        SCRIPTS["skills/watch/scripts/"]
        HOOKS["hooks/"]
    end

    subgraph "Claude Code Environment"
        JSON["~/.claude/plugins/installed_plugins.json"]
        CACHE["DEST (Plugin Cache Path)"]
    end

    ROOT -- "rsync -a" --> CACHE
    JSON -- "PLUGIN_KEY lookup" --> CACHE
    
    subgraph "Key Code Entities"
        V1["PLUGIN_KEY: 'watch@claude-video'"]
        V2["INSTALLED_JSON: path to manifest"]
    end
    
    V1 -.-> JSON
    V2 -.-> JSON
```
**Sources:** [dev-sync.sh:17-19](), [dev-sync.sh:40-53](), [AGENTS.md:7-14]()

---

### Usage Summary

| Command | Effect |
| :--- | :--- |
| `./dev-sync.sh` | Syncs current repo to the active Claude Code plugin directory [dev-sync.sh:11](). |
| `./dev-sync.sh --dry-run` | Shows a list of files that would be updated [dev-sync.sh:12](). |
| `./dev-sync.sh /tmp/test-plugin` | Syncs the repo to an explicit directory for testing [dev-sync.sh:13](). |
| `WATCH_INSTALL_PATH=/path ./dev-sync.sh` | Uses the environment variable to define the destination [dev-sync.sh:33](). |

**Sources:** [dev-sync.sh:10-14](), [dev-sync.sh:31-34]()

---

# Page: Glossary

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