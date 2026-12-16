<!-- source: DeepWiki mcp.deepwiki.com · repo THU-MAIC/OpenMAIC · page 7 Media & Assets · fetched 2026-11-19 -->

# Media & Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/media/image-providers.ts](lib/media/image-providers.ts)
- [lib/media/types.ts](lib/media/types.ts)
- [lib/media/video-providers.ts](lib/media/video-providers.ts)
- [tests/media/minimax-video-provider.test.ts](tests/media/minimax-video-provider.test.ts)
- [tests/media/video-polled-adapters.test.ts](tests/media/video-polled-adapters.test.ts)
- [tests/media/video-provider-catalog.test.ts](tests/media/video-provider-catalog.test.ts)

</details>



This page documents the media generation, processing, and export subsystems in OpenMAIC. It serves as a high-level overview of image and video generation providers, text-to-speech (TTS) integration, PDF document parsing, knowledge retrieval, web search, asset management, and the export system for creating PowerPoint presentations, resource packs, and MP4 videos.

For details on configuring media providers and API keys, see [Media Provider Configuration](#8.3). For how media assets are utilized during runtime playback, see [Playback Engine & Actions](#3.3).

---

## Overview

OpenMAIC's media subsystem manages diverse content types through pluggable provider abstractions and a unified asset registry. The architecture decouples generation requests from backend vendor APIs, allowing seamless routing across cloud providers and local runtimes. It handles generation, caching, storage, and serving of media content optimized for classrooms, supporting rich interactive content like images, videos, audio narrations, and document materials.

| Media Category          | Role & Description                                         | Relevant Modules & Components                                               |
|------------------------|------------------------------------------------------------|---------------------------------------------------------------------------|
| **Image Generation**    | Visual assets for slides, whiteboard, and illustrations    | `IMAGE_PROVIDERS` registry ([lib/media/image-providers.ts:39-176]()), server-side media generation ([lib/server/classroom-media-generation.ts:1-159]()), agent runtime tool ([lib/server/agent-runtime/generate-image.ts:1-181]()) |
| **Video Generation**    | Synthetic video clips with asynchronous task polling       | `VIDEO_PROVIDERS` catalog ([lib/media/video-providers.ts:34-134]()), video generation adapters ([lib/media/adapters/seedance-adapter.ts](), [lib/media/adapters/kling-adapter.ts](), etc.) |
| **Text-to-Speech (TTS)**| Voice narration synthesis, cloning, playback, and recording| `lib/audio/` subsystem handling integration with VoxCPM2 and Qwen TTS providers |
| **PDF & Document Processing**| Ingests and parses multi-format study materials          | Parsers including Unpdf, MinerU, AliDocMind                                |
| **Export System**       | Powers exports to PPTX, ZIP resource packs, narration scripts, and video pipelines using VideoTimeline IR and Hyperframes emitter | `lib/export/`, `packages/pptxgenjs/`, `packages/mathml2omml/`, `render-service` container |
| **RAG & Knowledge Retrieval**    | Enables retrieval-augmented generation from indexed classroom knowledge | `lib/rag/` module handling document chunking and context retrieval         |
| **Web Search Integration**       | Provides real-time web search results for generation prompts           | `/api/web-search` endpoint, adapter pattern, key resolution                |
| **Asset Pool & Media Byte Resolution** | Manages durable content-addressed media assets with caching and quotas | Content-addressed asset registry, blob stores, proxies                     |

---

## Image Provider Abstraction

OpenMAIC supports a rich set of image generation backends orchestrated under a unified provider abstraction. The system currently integrates:

- **Seedream** (ByteDance SDXL-based generation)
- **OpenAI Image API**
- **Qwen Image** (Alibaba Cloud Wanx)
- **Nano Banana** (Google Gemini-based)
- **MiniMax Image**, **Grok Image (xAI)**, **ComfyUI Image (local runtime)**
- **Lemonade** (local Stable Diffusion variant)
- **OpenRouter Image** (proxy to multiple providers)

The provider configurations, including supported models, aspect ratios, style options, and resolution limits, are declared in the `IMAGE_PROVIDERS` registry ([lib/media/image-providers.ts:39-176]()). Server-side logic resolves API keys, base URLs, and model pins for generation calls ([lib/server/provider-config.ts:11-31]()).

Generation requests route through provider-specific adapters that handle the API calls and result parsing (e.g., `generateWithSeedream`, `generateWithQwenImage`) with response validation and retry logic.

**Image Generation Integration Diagram**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserRequest["User Image Request"]
        ModelChoice["Selected Image Model"]
    end

    subgraph "CodeEntitySpace"
        IMAGE_PROVIDERS["IMAGE_PROVIDERS\n(lib/media/image-providers.ts)"]
        PROBEAUTH["probeAuth\n(lib/media/probe-auth.ts)"]
        SEEDREAM["generateWithSeedream\n(lib/media/adapters/seedream-adapter.ts)"]
        QWEN["generateWithQwenImage\n(lib/media/adapters/qwen-image-adapter.ts)"]
        GROK["generateWithGrokImage\n(lib/media/adapters/grok-image-adapter.ts)"]
        COMFYUI["generateWithComfyuiImage\n(lib/media/adapters/comfyui-image-adapter.ts)"]
        LEMONADE["generateWithLemonadeImage\n(lib/media/adapters/lemonade-image-adapter.ts)"]

        UserRequest --> IMAGE_PROVIDERS
        ModelChoice --> IMAGE_PROVIDERS
        IMAGE_PROVIDERS --> PROBEAUTH
        IMAGE_PROVIDERS --> SEEDREAM
        IMAGE_PROVIDERS --> QWEN
        IMAGE_PROVIDERS --> GROK
        IMAGE_PROVIDERS --> COMFYUI
        IMAGE_PROVIDERS --> LEMONADE
    end
```

For provider-specific constraints, supported aspect ratios (`16:9`, `4:3`, `1:1`, `9:16`), and how image sizes are resolved, see [Image Generation (#7.1)](./7.1.md).

**Sources:** [lib/media/image-providers.ts:39-176](), [lib/media/adapters/seedance-adapter.ts](), [lib/media/adapters/qwen-image-adapter.ts](), [lib/server/classroom-media-generation.ts:1-159]()

---

## Video Generation & Polled Tasks

Video generation is designed for asynchronous task submission and polling to manage potentially long-running provider processing. The system supports a wide range of providers known in the code as:

- Seedance (ByteDance)
- Kling (Kuaishou)
- MiniMax Video
- Grok Video (xAI)
- HappyHorse (Alibaba Cloud Model Studio)
- OpenRouter Video (proxy to multiple backends)

The `VIDEO_PROVIDERS` catalog ([lib/media/video-providers.ts:34-134]()) defines their capabilities, including supported aspect ratios, durations, resolutions, and models.

Adapters submit video generation jobs and use a polling loop (`runPolledTask` in `lib/media/polled-task.ts`) to monitor status until completion, then fetch results. The design accommodates provider-specific timeout, error handling, and retries.

**Async Video Polling Architecture**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        VideoPrompt["Video Prompt & Options"]
    end

    subgraph "CodeEntitySpace"
        SubmitTask["submitSeedanceTask / submitTask\n(lib/media/adapters/)"]
        PollTask["pollSeedanceTask / pollTask\n(lib/media/adapters/)"]
        PolledTask["runPolledTask\n(lib/media/polled-task.ts)"]
        VideoResult["VideoGenerationResult"]

        VideoPrompt --> SubmitTask
        SubmitTask -->|"Task ID"| PolledTask
        PolledTask --> PollTask
        PollTask -->|"Status: succeeded"| VideoResult
        PollTask -->|"Status: pending"| PolledTask
    end
```

For full details on video provider models, polling lifecycle, and normalization of generation options, see [Video Generation (#7.5)](./7.5.md).

**Sources:** [lib/media/video-providers.ts:34-134](), [tests/media/video-polled-adapters.test.ts:30-65](), [tests/media/minimax-video-provider.test.ts:31-82]()

---

## Text-to-Speech (TTS)

OpenMAIC’s TTS subsystem synthesizes voice narrations for classroom materials. It integrates multiple providers including VoxCPM2, Qwen TTS, and supports advanced features such as:

- Voice selection and persona timbre shaping
- Playback speed, volume, and mute controls
- Voice cloning with VoxCPM2 and auto voice generation linked to agent personas
- ASR and audio recording for user input

The server-side generation is invoked similarly to media generation, with rate limiting and provider key resolution.

For implementation specifics, voice management, and playback control, see the [Text-to-Speech (TTS) & ASR (#7.2)](./7.2.md) child page.

**Sources:** [lib/media/types.ts:1-193]()

---

## PDF & Document Processing

Document ingestion is crucial for material upload and parsing to feed generation and knowledge retrieval.

OpenMAIC supports:

- Zero-configuration, local parsing using Unpdf
- Advanced academic and structured document extraction using MinerU
- Semantic document processing with AliDocMind
- Multi-format uploads beyond PDFs, including videos and audio files

Parsing extracts text, images, and metadata within size limits, enabling downstream indexing and content-aware generation.

For detailed document processing workflows and supported formats, see [PDF & Document Processing (#7.3)](./7.3.md).

**Sources:** [lib/media/types.ts:1-346]()

---

## Export System

The export subsystem packages classroom content into various user-ready formats:

- PowerPoint presentations generated via the custom `pptxgenjs` package, augmented by `mathml2omml` for math rendering
- Resource pack ZIP archives containing presentation assets
- Narration script exports to support voiceover and subtitling
- MP4 video exports designed through an intermediate representation (`VideoTimeline`) and emitted by the `Hyperframes` video emitter, employing an isolated `render-service` container for secure scalable rendering

Exports can be triggered via the UI and support incremental generation with API calls.

See [Export System (#7.4)](./7.4.md) for comprehensive export documentation.

**Sources:** [packages/pptxgenjs/package.json]()

---

## RAG & Knowledge Retrieval

The retrieval-augmented generation (RAG) subsystem enables enhanced prompt context by ingesting and chunking documents into semantic indices. It supports multiple knowledge modalities, allowing agents to query relevant classroom material dynamically during generation.

Located under `lib/rag/`, this subsystem manages document chunking, ingestion pipelines, lexical indexes, and context retrieval for generation tools and agent skill calls.

For technical details and usage patterns, see [RAG & Knowledge Retrieval (#7.6)](./7.6.md).

**Sources:** [lib/media/types.ts:1-346]()

---

## Web Search Integration

OpenMAIC integrates external web search results to enrich generation prompts. This subsystem exposes `/api/web-search` endpoints, employs provider adapter patterns, performs server-side key resolution, and includes specialized sub-sources like Baidu for Chinese-language content.

Results feed back into prompt construction dynamically supporting up-to-date factual content.

Detailed information is available in [Web Search & Web Fetch (#7.7)](./7.7.md).

**Sources:** [lib/media/types.ts:1-346]()

---

## Asset Pool & Media Byte Resolution

The content-addressed asset registry underpins durable media management:

- Assets are identified by unique content-based IDs (`ast_` prefix)
- Media bytes are stored in blob stores with multiple backends (browser local, HTTP proxy, PostgreSQL, S3)
- Asset quotas and cleanup maintain storage health
- Proxy media serving transparently caches remote resources
- Helpers abstract resolving stored bytes by asset ID for downstream use in playback and persistence

This system ensures efficient, consistent media reference handling across all components.

See [Asset Pool & Media Byte Resolution (#7.8)](./7.8.md) for design specifics and API contracts.

**Sources:** [lib/media/types.ts:1-346]()

---

# Summary Diagram: From Natural Language Requests to Media Code Entities

```mermaid
flowchart LR
  subgraph NaturalLanguageSpace
    NL_ImgReq["User Image Request"]
    NL_VidReq["User Video Request"]
    NL_TTSReq["User TTS Request"]
  end

  subgraph ImageStack["Image Provider Code Entities"]
    IP_REG["IMAGE_PROVIDERS\n(lib/media/image-providers.ts)"]
    IP_SEEDREAM["generateWithSeedream\n(lib/media/adapters/seedream-adapter.ts)"]
    IP_QWEN["generateWithQwenImage\n(lib/media/adapters/qwen-image-adapter.ts)"]
    IP_GROK["generateWithGrokImage\n(lib/media/adapters/grok-image-adapter.ts)"]
    IP_COMFYUI["generateWithComfyuiImage\n(lib/media/adapters/comfyui-image-adapter.ts)"]
    IP_LEMONADE["generateWithLemonadeImage\n(lib/media/adapters/lemonade-image-adapter.ts)"]
  end

  subgraph VideoStack["Video Provider Code Entities"]
    VP_REG["VIDEO_PROVIDERS\n(lib/media/video-providers.ts)"]
    VP_SEEDANCE["generateWithSeedance\n(lib/media/adapters/seedance-adapter.ts)"]
    VP_KLING["generateWithKling\n(lib/media/adapters/kling-adapter.ts)"]
    VP_MINIMAX["generateWithMiniMaxVideo\n(lib/media/adapters/minimax-video-adapter.ts)"]
  end

  subgraph TTSStack["TTS Provider Code Entities"]
    TTS_REG["TTS Subsystem\n(lib/audio/)"]
  end

  NL_ImgReq --> IP_REG
  IP_REG --> IP_SEEDREAM
  IP_REG --> IP_QWEN
  IP_REG --> IP_GROK
  IP_REG --> IP_COMFYUI
  IP_REG --> IP_LEMONADE

  NL_VidReq --> VP_REG
  VP_REG --> VP_SEEDANCE
  VP_REG --> VP_KLING
  VP_REG --> VP_MINIMAX

  NL_TTSReq --> TTS_REG
```

---

This page serves as a gateway to the detailed child pages covering each media and asset subsystem:

- [Image Generation (#7.1)](./7.1.md)
- [Text-to-Speech (TTS) & ASR (#7.2)](./7.2.md)
- [PDF & Document Processing (#7.3)](./7.3.md)
- [Export System (#7.4)](./7.4.md)
- [Video Generation (#7.5)](./7.5.md)
- [RAG & Knowledge Retrieval (#7.6)](./7.6.md)
- [Web Search & Web Fetch (#7.7)](./7.7.md)
- [Asset Pool & Media Byte Resolution (#7.8)](./7.8.md)
- [Standalone HTML Player (#7.9)](./7.9.md)

Each child page expands on the concepts, implementation details, usage patterns, and configuration options relevant to its domain.

---

**Sources:**  
- [lib/media/image-providers.ts:39-176]()  
- [lib/media/video-providers.ts:34-134]()  
- [lib/media/types.ts:1-346]()  
- [tests/media/video-polled-adapters.test.ts:30-65]()  
- [tests/media/minimax-video-provider.test.ts:31-82]()

---

