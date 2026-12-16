<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-MCP · page 3 Available Tools · fetched 2026-12-14 -->

# Available Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [minimax_mcp/server.py](minimax_mcp/server.py)

</details>



This document provides a high-level overview of the tools available in the MiniMax Model Context Protocol (MCP) Server. These tools allow MCP clients to interact with MiniMax's generative APIs for audio, video, image, and music production.

For detailed information on specific tool categories, please refer to the child pages linked in each section.

## Tools Summary

The MiniMax MCP Server exposes several tools through the `FastMCP` instance defined in `minimax_mcp/server.py`.

| Tool Name | Category | Primary Endpoint | Description |
|-----------|----------|------------------|-------------|
| `text_to_audio` | [Text-to-Audio](#3.1) | `/v1/t2a_v2` | Converts text to speech with high-quality voices. |
| `list_voices` | [Text-to-Audio](#3.1) | `/v1/get_voice` | Lists available system and cloned voices. |
| `voice_clone` | [Voice Cloning](#3.2) | `/v1/voice_clone` | Creates a new voice from an audio sample. |
| `voice_design` | [Voice Cloning](#3.2) | `/v1/voice_design` | Creates a voice based on a text description. |
| `generate_video` | [Video Generation](#3.3) | `/v1/video_generation` | Generates video from text or images. |
| `text_to_image` | [Image Generation](#3.4) | `/v1/image_generation` | Generates high-quality images from text. |
| `music_generation`| [Music Generation](#3.5)| `/v1/music_generation`| Generates music with lyrics and style prompts. |

Sources: [minimax_mcp/server.py:75-489](), [minimax_mcp/server.py:530-610]()

## Tool Architecture

The following diagram bridges the **Natural Language Space** (user requests) to the **Code Entity Space** (specific tool functions and API clients).

```mermaid
graph TD
    subgraph "MCP Interface Layer"
        MCP["mcp (FastMCP)"]
    end

    subgraph "Tool Implementation (minimax_mcp/server.py)"
        T2A["text_to_audio()"]
        VC["voice_clone()"]
        GV["generate_video()"]
        MG["music_generation()"]
        TI["text_to_image()"]
    end

    subgraph "API Client (minimax_mcp/client.py)"
        AC["MinimaxAPIClient"]
        POST["post()"]
        GET["get()"]
    end

    subgraph "External MiniMax API"
        V1_T2A["/v1/t2a_v2"]
        V1_VG["/v1/video_generation"]
        V1_MG["/v1/music_generation"]
    end

    MCP --> T2A
    MCP --> VC
    MCP --> GV
    MCP --> MG
    MCP --> TI

    T2A & VC & GV & MG & TI --> POST
    POST --> AC
    AC --> V1_T2A
    AC --> V1_VG
    AC --> V1_MG
```

Sources: [minimax_mcp/server.py:45-46](), [minimax_mcp/client.py:48-76]()

## Tool Categories

### Text-to-Audio
The `text_to_audio` tool supports advanced speech synthesis features, including emotion control ("happy", "sad", "neutral"), pitch adjustment, and language boosting for multilingual support. It utilizes the `DEFAULT_SPEECH_MODEL` by default.

For details, see [Text-to-Audio](#3.1).
Sources: [minimax_mcp/server.py:75-145](), [minimax_mcp/const.py:31-45]()

### Voice Cloning & Design
Beyond standard TTS, the server provides `voice_clone` for duplicating existing voices from audio files and `voice_design` for generating synthetic voices from text prompts (e.g., "a deep male voice with a British accent").

For details, see [Voice Cloning](#3.2).
Sources: [minimax_mcp/server.py:180-266](), [minimax_mcp/server.py:530-583]()

### Video Generation
The `generate_video` tool supports the **MiniMax-Hailuo-02** model family. It handles both Text-to-Video (T2V) and Image-to-Video (I2V) workflows. Because video generation is asynchronous, the server also provides `query_video_generation` to poll for task completion.

For details, see [Video Generation](#3.3).
Sources: [minimax_mcp/server.py:289-411](), [minimax_mcp/const.py:51-57]()

### Image Generation
The `text_to_image` tool interfaces with the `/v1/image_generation` endpoint. It includes a `prompt_optimizer` flag which, when enabled, allows the MiniMax model to expand and refine user prompts for better visual results.

For details, see [Image Generation](#3.4).
Sources: [minimax_mcp/server.py:414-488]()

### Music Generation
The `music_generation` tool uses the `music-2.6` model. It allows users to provide both a style prompt and structured lyrics using tags like `[Intro]`, `[Verse]`, and `[Chorus]`.

For details, see [Music Generation](#3.5).
Sources: [minimax_mcp/server.py:586-646]()

## Data Flow: From Request to Resource

This diagram illustrates how tools handle data based on the `resource_mode` (URL vs. Local).

```mermaid
sequenceDiagram
    participant U as User/Client
    participant T as Tool Function
    participant C as MinimaxAPIClient
    participant FS as File System
    
    U->>T: Call Tool (e.g., generate_video)
    T->>C: post(endpoint, payload)
    C-->>T: response_data (JSON)
    
    alt resource_mode == "url"
        T-->>U: TextContent("Success. URL: ...")
    else resource_mode == "local"
        T->>FS: build_output_path()
        T->>FS: write(audio_bytes / video_file)
        T-->>U: TextContent("Success. File saved as: ...")
    end
```

Sources: [minimax_mcp/server.py:111-138](), [minimax_mcp/server.py:376-395](), [minimax_mcp/utils.py:11-30]()

## Cost and Usage Warnings
Most tools in this server connect to paid MiniMax API endpoints.
1. **Cost Warning:** Tools like `text_to_audio`, `generate_video`, and `music_generation` incur costs per use or per character/second.
2. **First-Use Charge:** Voice cloning features are typically charged upon the first synthesis using the cloned voice.
3. **Free Tools:** `list_voices` and `play_audio` are utility tools and do not incur API costs.

Sources: [minimax_mcp/server.py:4-12]()

---

