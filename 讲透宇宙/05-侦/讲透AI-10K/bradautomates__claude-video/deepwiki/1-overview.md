<!-- source: DeepWiki mcp.deepwiki.com · repo bradautomates/claude-video · page 1 Overview · fetched 2026-11-19 -->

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

