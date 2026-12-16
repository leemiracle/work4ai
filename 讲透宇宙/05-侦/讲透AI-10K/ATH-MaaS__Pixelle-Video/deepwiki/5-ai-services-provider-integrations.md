<!-- source: DeepWiki mcp.deepwiki.com · repo ATH-MaaS/Pixelle-Video · page 5 AI Services & Provider Integrations · fetched 2026-11-19 -->

# AI Services & Provider Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [NOTICE](NOTICE)
- [api/dependencies.py](api/dependencies.py)
- [packaging/windows/config/build_config.yaml](packaging/windows/config/build_config.yaml)
- [pixelle_video/config/__init__.py](pixelle_video/config/__init__.py)
- [pixelle_video/config/manager.py](pixelle_video/config/manager.py)
- [pixelle_video/llm_presets.py](pixelle_video/llm_presets.py)
- [pixelle_video/services/llm_service.py](pixelle_video/services/llm_service.py)
- [pixelle_video/services/tts_service.py](pixelle_video/services/tts_service.py)
- [pixelle_video/utils/llm_util.py](pixelle_video/utils/llm_util.py)
- [web/components/settings.py](web/components/settings.py)

</details>



This page provides a high-level overview of the AI service layer in Pixelle-Video. The system is designed with a provider-agnostic architecture, allowing it to interface with local models (Ollama, Edge TTS), self-hosted ComfyUI instances, and various commercial cloud APIs (OpenAI, DashScope, Kling, etc.).

All AI services are managed by the `PixelleVideoCore` hub [pixelle_video/service.py:23-23](), which ensures that configuration changes are propagated through the `ConfigManager` singleton [pixelle_video/config/manager.py:25-25]().

### AI Service Architecture Overview

The architecture bridges the gap between the "Natural Language Space" (prompts, scripts) and the "Code Entity Space" (API clients, workflow JSONs) through specialized service classes.

**Service-Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Topic["Topic / Script"]
        VisualDesc["Visual Descriptions"]
    end

    subgraph "Service Layer (Code Entity Space)"
        LLM["LLMService"]
        TTS["TTSService"]
        Media["MediaService / APIProviderMediaService"]
    end

    subgraph "Provider Space"
        OpenAI["OpenAI / Qwen / Ollama"]
        Edge["Edge TTS / ComfyUI TTS"]
        Comfy["ComfyUI / RunningHub"]
        CloudMedia["Kling / DashScope / ARK"]
    end

    Topic --> LLM
    VisualDesc --> Media
    LLM --> OpenAI
    TTS --> Edge
    Media --> Comfy
    Media --> CloudMedia
    
    style LLM stroke-dasharray: 5 5
    style TTS stroke-dasharray: 5 5
    style Media stroke-dasharray: 5 5
```
**Sources:** [pixelle_video/services/llm_service.py:31-31](), [pixelle_video/services/tts_service.py:30-30](), [pixelle_video/service.py:23-60]()

---

### LLM Service

The `LLMService` handles all text generation tasks, including scriptwriting, visual planning, and asset analysis. It uses a "client-per-call" pattern [pixelle_video/services/llm_service.py:162-163]() to support dynamic parameter overrides and hot-reloading of API credentials from `ConfigManager` [pixelle_video/services/llm_service.py:69-81]().

*   **Standardization**: All providers (OpenAI, Claude, DeepSeek, Qwen, Ollama) are accessed via the OpenAI SDK protocol [pixelle_video/services/llm_service.py:37-45]().
*   **Structured Output**: Supports Pydantic schema injection to ensure the LLM returns valid JSON for storyboards and prompts [pixelle_video/services/llm_service.py:139-140]().
*   **Discovery**: Includes utility functions to fetch available models from the provider's `/v1/models` endpoint [pixelle_video/utils/llm_util.py:54-54]().

For implementation details, model presets, and parsing strategies, see **[LLM Service](#5.1)**.

**Sources:** [pixelle_video/services/llm_service.py:31-161](), [pixelle_video/llm_presets.py:22-60](), [pixelle_video/utils/llm_util.py:96-110]()

---

### TTS Service

The `TTSService` converts generated narrations into audio files. It operates in two primary modes determined by the `inference_mode` configuration [pixelle_video/services/tts_service.py:115-115]():

1.  **Local Mode**: Uses `edge-tts` for high-quality, zero-cost synthesis without external GPU requirements [pixelle_video/services/tts_service.py:141-147]().
2.  **Workflow Mode**: Inherits from `ComfyBaseService` to execute complex TTS workflows (e.g., GPT-SoVITS, CosyVoice) on ComfyUI or RunningHub [pixelle_video/services/tts_service.py:30-30]().

The service handles speed-to-rate conversion [pixelle_video/services/tts_service.py:168-168]() and voice selection via a standardized catalog [pixelle_video/tts_voices.py]().

For details on voice cloning and workflow resolution, see **[TTS Service](#5.2)**.

**Sources:** [pixelle_video/services/tts_service.py:30-140](), [pixelle_video/utils/tts_util.py:26-26]()

---

### Media Generation Services

Media generation is split between workflow-based execution and direct API adapters.

*   **MediaService**: Manages media generation via ComfyUI JSON workflows. It utilizes `ComfyKit` to handle node injection and remote execution [pixelle_video/service.py:114-118]().
*   **APIProviderMediaService**: Provides direct integration with commercial media APIs (Kling AI, Alibaba DashScope, ByteDance ARK) for users who do not wish to maintain a ComfyUI server.

**Media Provider Dispatch Logic**

```mermaid
graph LR
    Core["PixelleVideoCore"] -- "generate_video()" --> Pipeline["VideoPipeline"]
    Pipeline -- "produce_frame()" --> MediaSvc["MediaService / APIProviderMediaService"]
    
    MediaSvc -- "Workflow" --> Comfy["ComfyUI / RunningHub"]
    MediaSvc -- "Direct API" --> DashScope["DashScope (Qwen-VL/Wan)"]
    MediaSvc -- "Direct API" --> Kling["Kling AI"]
    MediaSvc -- "Direct API" --> ARK["Volcengine ARK"]
```

For information on capability metadata, prompt neutralization, and duration normalization, see **[Media Generation Services](#5.3)**.

**Sources:** [pixelle_video/service.py:100-130](), [pixelle_video/config/manager.py:150-156]()

---

### Provider Configuration & Discovery

System configuration is managed through `web/components/settings.py`, which provides a UI for:
*   Selecting LLM presets (Qwen, GPT-4o, etc.) [web/components/settings.py:42-60]().
*   Testing LLM connections and fetching model lists [web/components/settings.py:145-153]().
*   Configuring ComfyUI/RunningHub endpoints [web/components/settings.py:32-32]().

**Sources:** [web/components/settings.py:24-155](), [pixelle_video/config/manager.py:109-128]()

---

