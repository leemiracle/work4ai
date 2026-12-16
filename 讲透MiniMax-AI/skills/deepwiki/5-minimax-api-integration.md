<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/skills · page 5 MiniMax API Integration · fetched 2026-12-14 -->

# MiniMax API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/frontend-dev/scripts/minimax_image.py](skills/frontend-dev/scripts/minimax_image.py)
- [skills/frontend-dev/scripts/minimax_music.py](skills/frontend-dev/scripts/minimax_music.py)
- [skills/frontend-dev/scripts/minimax_tts.py](skills/frontend-dev/scripts/minimax_tts.py)
- [skills/frontend-dev/scripts/minimax_video.py](skills/frontend-dev/scripts/minimax_video.py)
- [skills/minimax-multimodal-toolkit/SKILL.md](skills/minimax-multimodal-toolkit/SKILL.md)

</details>



The MiniMax API Integration provides a unified set of tools and scripts for generating high-fidelity media assets across various skills in the repository. These integrations allow AI agents to programmatically create text, images, videos, speech, and music to enhance frontend projects, create marketing materials, or generate social media content.

## Overview of Media Services

The repository integrates with the MiniMax generative platform via a set of Python scripts located in `skills/frontend-dev/scripts/` and the standalone `mmx-cli` tool [skills/minimax-multimodal-toolkit/SKILL.md:1-8](). These tools handle authentication, payload construction, and asynchronous task management for long-running generations like video and music.

### System Architecture: Media Generation Pipeline

The following diagrams illustrate how the codebase bridges the gap between natural language requests and the MiniMax API entities.

**Media API Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt (e.g., 'A cat in space')"]
        Lyrics["Lyrics with Structure Tags [verse]"]
    end

    subgraph "Code Entity Space (Scripts & CLI)"
        MMX_CLI["mmx-cli (Node.js)"]
        ImageGen["minimax_image.py"]
        VideoGen["minimax_video.py"]
        TTSGen["minimax_tts.py"]
        MusicGen["minimax_music.py"]
    end

    subgraph "MiniMax API Space"
        API_Img["/image_generation"]
        API_Vid["/video_generation"]
        API_T2A["/t2a_v2 (TTS)"]
        API_Music["/music_generation"]
    end

    UserPrompt --> MMX_CLI
    UserPrompt --> ImageGen
    Lyrics --> MusicGen
    ImageGen -- "POST" --> API_Img
    VideoGen -- "POST" --> API_Vid
    TTSGen -- "POST" --> API_T2A
    MusicGen -- "POST" --> API_Music
```
**Sources:** [skills/frontend-dev/scripts/minimax_image.py:39-65](), [skills/frontend-dev/scripts/minimax_video.py:46-75](), [skills/frontend-dev/scripts/minimax_tts.py:29-76](), [skills/frontend-dev/scripts/minimax_music.py:29-74]()

**Task Management & Polling**
```mermaid
graph LR
    subgraph "Code Entity Space"
        create_task["create_task()"]
        poll_task["poll_task()"]
        download_video["download_video()"]
    end

    subgraph "MiniMax API Space"
        POST_Vid["/video_generation"]
        QUERY_Vid["/query/video_generation"]
        GET_File["/files/retrieve"]
    end

    create_task -- "Submit" --> POST_Vid
    POST_Vid -- "task_id" --> poll_task
    poll_task -- "Status Check" --> QUERY_Vid
    QUERY_Vid -- "file_id (Success)" --> download_video
    download_video -- "Get URL" --> GET_File
```
**Sources:** [skills/frontend-dev/scripts/minimax_video.py:46-135]()

## Global Configuration

All MiniMax API interactions require an API key and follow a consistent environment setup across Python scripts. The `mmx-cli` tool stores credentials locally.

| Variable | Description | Requirement |
| :--- | :--- | :--- |
| `MINIMAX_API_KEY` | Your MiniMax platform secret key | Required for Python scripts [skills/frontend-dev/scripts/minimax_image.py:20-20]() |
| `MINIMAX_API_BASE` | API Endpoint (Global or CN) | Required for Python scripts [skills/frontend-dev/scripts/minimax_image.py:23-25]() |
| `~/.mmx/credentials.json` | Local credential storage | Used by `mmx-cli` [skills/minimax-multimodal-toolkit/SKILL.md:16-17]() |

Scripts verify the presence of the `MINIMAX_API_KEY` before attempting network requests, raising a `SystemExit` if missing [skills/frontend-dev/scripts/minimax_image.py:31-32]().

## Image & Video Generation

The image and video pipelines support high-resolution media creation with advanced controls.

*   **Image Generation**: Uses the `image-01` model. It supports specific aspect ratios (e.g., `1:1`, `16:9`, `21:9`) and a `prompt_optimizer` to enhance descriptive quality [skills/frontend-dev/scripts/minimax_image.py:27-55]().
*   **Video Generation**: Primarily utilizes `MiniMax-Hailuo-2.3`. It handles the asynchronous lifecycle (Submit → Poll → Download) and supports camera control commands embedded in prompts [skills/frontend-dev/scripts/minimax_video.py:140-162]().

For detailed implementation patterns, aspect ratio lists, and camera control commands, see **[Image & Video Generation](#5.1)**.

**Sources:** [skills/frontend-dev/scripts/minimax_image.py:1-137](), [skills/frontend-dev/scripts/minimax_video.py:1-187]()

## Audio: TTS & Music Generation

The repository provides specialized tools for generating vocal and musical assets, utilized in `frontend-dev` and music-specific skills.

*   **Text-to-Speech (TTS)**: The `minimax_tts.py` script uses the `speech-2.8-hd` model by default. It allows control over `voice_id`, `speed`, `pitch`, and `emotion` tags [skills/frontend-dev/scripts/minimax_tts.py:29-41]().
*   **Music Generation**: The `minimax_music.py` script and `mmx music` command support complex song creation. Features include `lyrics_optimizer`, instrumental toggles, and specific audio settings for bitrate and sample rate [skills/frontend-dev/scripts/minimax_music.py:29-62]().

For the voice catalog reference, music prompt syntax, and CLI flag details, see **[Audio: TTS & Music Generation](#5.2)**.

**Sources:** [skills/frontend-dev/scripts/minimax_tts.py:1-127](), [skills/frontend-dev/scripts/minimax_music.py:1-157]()

## Integration Patterns

The MiniMax APIs are consumed by skills in three primary ways:

1.  **Direct CLI Usage**: Agents use `mmx-cli` for quick media generation and resource management in non-interactive modes using `--quiet` and `--output json` flags [skills/minimax-multimodal-toolkit/SKILL.md:27-38]().
2.  **Asset Pipelines**: The `gif-sticker-maker` uses `minimax_image.py` and `minimax_video.py` to create and animate characters [skills/frontend-dev/scripts/minimax_image.py:7-9]().
3.  **Music Specialization**: Skills like `buddy-sings` and `minimax-music-playlist` use the music generation API to create context-aware songs and personalized playlists.

For details on the specialized music skills and their orchestration, see **[Music Generation Skills (minimax-music-gen, buddy-sings, minimax-music-playlist)](#5.3)**.

### Common Script Arguments
Across the Python utility scripts, several standard arguments are maintained:
*   `-o`, `--output`: Destination file path [skills/frontend-dev/scripts/minimax_image.py:88]().
*   `--model`: Overrides the default generative model [skills/frontend-dev/scripts/minimax_tts.py:95]().
*   `--prompt_optimizer` / `--optimize`: Allows the engine to refine prompts for better results [skills/frontend-dev/scripts/minimax_image.py:93]().

**Sources:** [skills/frontend-dev/scripts/minimax_image.py:86-95](), [skills/frontend-dev/scripts/minimax_video.py:161-172](), [skills/minimax-multimodal-toolkit/SKILL.md:31-39]()

---

