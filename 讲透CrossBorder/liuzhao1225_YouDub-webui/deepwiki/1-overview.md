<!-- source: DeepWiki mcp.deepwiki.com · repo liuzhao1225/YouDub-webui · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [apps/web/public/qq-group-618246010.jpg](apps/web/public/qq-group-618246010.jpg)

</details>



YouDub-webui is an automated video localization and dubbing platform designed to transform videos from platforms like YouTube and Bilibili into dubbed versions in a target language. Unlike many demo-only tools, YouDub-webui is a production-hardened system used by creators to manage high-volume video localization workflows, specifically optimized for **YouTube English → Chinese** and **Bilibili Chinese → English** [README.md:11-15]().

The system automates the entire lifecycle of video localization: downloading source media, separating vocals from background music (BGM), transcribing speech (ASR), translating text via LLMs, generating cloned voiceovers (TTS), and synthesizing the final video with hardcoded subtitles [README.en.md:13-15]().

## System Architecture

YouDub-webui utilizes a modern web architecture consisting of a **FastAPI** backend and a **Next.js** frontend [README.md:234-241]().

### High-Level Component Interaction

The system follows a producer-consumer pattern where the frontend submits tasks to a persistent SQLite database, and a background worker executes the multi-stage pipeline.

```mermaid
graph TD
    subgraph "Frontend (Next.js)"
        UI["User Interface (App Router)"]
        Polling["Task Status Polling"]
    end

    subgraph "Backend (FastAPI)"
        API["FastAPI Routes (backend/app/main.py)"]
        DB[("SQLite (tasks.db)")]
        Worker["Background Worker (backend/app/worker.py)"]
    end

    subgraph "Processing Pipeline"
        PR["PipelineRunner (backend/pipeline/runner.py)"]
        Submodules["AI Models (Whisper, Demucs, VoxCPM2)"]
    end

    UI -->|"POST /api/tasks"| API
    API -->|"Write Task"| DB
    Worker -->|"Watch/Update"| DB
    Worker -->|"Execute"| PR
    PR -->|"Invoke"| Submodules
    Polling -->|"GET /api/tasks/{id}"| API
```
Sources: [README.md:234-255](), [backend/app/main.py:1-50](), [backend/app/worker.py:1-30]()

## Key Features

The platform provides a comprehensive toolset for video localization:

| Feature | Implementation Detail |
| :--- | :--- |
| **Video Download** | Supports YouTube and Bilibili via `yt-dlp` with proxy and cookie support [README.md:218-219](). |
| **Audio Separation** | Uses `Demucs` (htdemucs_ft) to isolate clean vocals for ASR and preserve original BGM [README.md:128](). |
| **Speech Recognition** | Powered by `Whisper` (large-v3-turbo) with word-level timestamps [README.md:77, 213](). |
| **Translation** | OpenAI-compatible API integration with parallel batch processing [README.md:214-217](). |
| **Text-to-Speech** | `VoxCPM2` for high-fidelity zero-shot voice cloning [README.md:221-222](). |
| **Synthesis** | FFmpeg-based mixing with `audiostretchy` for precise audio-visual alignment [README.md:83](). |

Sources: [README.md:11-23](), [README.md:208-223]()

## Data Flow and Pipeline

The core of the system is the `PipelineRunner`, which orchestrates nine distinct stages. Each stage generates artifacts stored in a dedicated `WORKFOLDER` [README.md:210]().

### Technical Data Flow

The diagram below maps the transition from natural language concepts to the specific code entities and artifacts generated during a run.

```mermaid
flowchart LR
    URL["Source URL / Local File"] -->|"/api/tasks"| S1["Stage: download"]
    S1 -->| "download.mp4" | S2["Stage: separate_audio"]
    S2 -->| "vocal.wav / bgm.wav" | S3["Stage: asr"]
    S3 -->| "asr.json" | S4["Stage: translate"]
    S4 -->| "translation.json" | S5["Stage: tts"]
    S5 -->| "tts_segments/*.wav" | S6["Stage: synthesize"]
    S6 -->| "final_video.mp4" | S7["Stage: generate_info"]
    
    subgraph "Code Entities"
        S1["SourceConfig (backend/pipeline/sources.py)"]
        S2["Demucs (backend/pipeline/steps/step010_demucs.py)"]
        S3["Whisper (backend/pipeline/steps/step020_asr.py)"]
        S4["OpenAI Client (backend/pipeline/steps/step030_translate.py)"]
        S5["VoxCPM2 (backend/pipeline/steps/step040_tts.py)"]
        S6["FFmpeg (backend/pipeline/steps/step050_synthesize.py)"]
    end
```
Sources: [README.md:208-223](), [backend/pipeline/runner.py:1-100]()

## Implementation Details

### Backend (FastAPI)
The backend manages the lifecycle of localization tasks. It uses `uvicorn` as the ASGI server [README.md:234](). Key responsibilities include:
- **Task Management**: Creating, rerunning, and deleting tasks via the `tasks.db` SQLite database.
- **Artifact Serving**: Providing endpoints to stream logs and download final synthesized videos.
- **Background Processing**: A single-threaded worker ensures that heavy GPU/CPU tasks (like Whisper or Demucs) do not overlap and exhaust system resources.

### Frontend (Next.js)
The frontend is built with Next.js 20+ and provides a dashboard for task monitoring [README.md:82]().
- **Task Submission**: Interface for entering URLs or uploading local files.
- **Real-time Monitoring**: Uses polling to fetch task status and stage-level progress from the backend.
- **Settings Management**: UI for configuring OpenAI keys, proxy ports, and model parameters which are persisted in the backend [README.md:208-223]().

## Next Steps

To dive deeper into the technical implementation or set up your own instance:
- **[System Architecture](2)**: Detailed breakdown of the backend, frontend, and database schema.
- **[Installation and Setup](3)**: Step-by-step guide to configuring the environment and dependencies.
- **[Pipeline Overview](5)**: Deep dive into the logic of each processing stage.

Sources: [README.md:118-126](), [README.md:233-261]()

---

