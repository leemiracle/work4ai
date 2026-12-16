<!-- source: DeepWiki mcp.deepwiki.com · repo LingyiChen-AI/AIComicBuilder · page 4 AI Provider Layer · fetched 2026-11-12 -->

# AI Provider Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/settings/provider-form.tsx
- src/lib/ai/model-limits.ts
- src/lib/ai/provider-factory.ts
- src/stores/model-store.ts

</details>



The AI Provider Layer is the abstraction system that decouples the application's generation logic from specific AI vendors. It provides a unified interface for text, image, and video generation, allowing the system to swap between providers (e.g., OpenAI, Gemini, Kling, Seedance) at runtime based on user configuration.

## Provider Abstraction Overview

The system categorizes AI capabilities into three primary types: `text`, `image`, and `video` [src/stores/model-store.ts:6-6](). Each category is governed by an interface that defines the expected behavior for generation and, in the case of video, status polling.

### Core Interfaces

*   **`AIProvider`**: Handles text generation (scripts, prompts) and image generation (frames, character turnarounds).
*   **`VideoProvider`**: Handles asynchronous video generation, including task submission and status polling.

The selection of a provider is managed by the `useModelStore`, which persists user-defined configurations for each capability [src/stores/model-store.ts:30-34]().

### Provider Selection Logic
At runtime, the system resolves which provider to use via a factory pattern. This resolution checks for project-specific overrides before falling back to global defaults configured in the settings.

**Provider Resolution Flow**
```mermaid
graph TD
    subgraph "Request Context"
        A["Pipeline Task"] --> B["resolveAIProvider / resolveVideoProvider"]
    end

    subgraph "Resolution Logic (provider-factory.ts)"
        B --> C{Project Config?}
        C -- "Yes" --> D["createAIProvider(config)"]
        C -- "No" --> E["getAIProvider() (Global Default)"]
    end

    subgraph "Code Entities"
        D --> F["OpenAIProvider"]
        D --> G["GeminiProvider"]
        D --> H["KlingVideoProvider"]
        D --> I["...others"]
    end
```
Sources: [src/lib/ai/provider-factory.ts:106-125](), [src/stores/model-store.ts:144-163]()

## Provider Factory

The `provider-factory.ts` serves as the central hub for instantiating provider classes based on a `Protocol` string. Supported protocols include `openai`, `gemini`, `seedance`, `ucloud-seedance`, `kling`, `wan`, and `dashscope` [src/stores/model-store.ts:5-5]().

| Function | Responsibility | Protocols Supported |
| :--- | :--- | :--- |
| `createAIProvider` | Instantiates text/image providers | `openai`, `gemini`, `kling`, `dashscope` |
| `createVideoProvider` | Instantiates video providers | `seedance`, `gemini`, `kling`, `wan`, `ucloud-seedance` |

Sources: [src/lib/ai/provider-factory.ts:27-104]()

## Model Configuration & Limits

Providers are configured via the `ProviderForm` component [src/components/settings/provider-form.tsx:55-55](). Users can define custom base URLs, API keys, and secret keys (required for Kling) [src/components/settings/provider-form.tsx:147-195]().

The system also enforces model-specific constraints, particularly for video duration. The `getModelMaxDuration` utility maps specific model IDs to their maximum supported output length (e.g., Kling V3 supports 15s, while Gemini Veo supports 8s) [src/lib/ai/model-limits.ts:1-33]().

**Model Capability Mapping**
```mermaid
graph LR
    subgraph "Capability: text"
        T1["OpenAI"]
        T2["Gemini"]
    end
    subgraph "Capability: image"
        I1["OpenAI (DALL-E)"]
        I2["Gemini"]
        I3["Kling (Image)"]
        I4["DashScope"]
    end
    subgraph "Capability: video"
        V1["Seedance / UCloud"]
        V2["Gemini (Veo)"]
        V3["Kling (Video)"]
        V4["Wan (百炼)"]
    end

    C["ProviderForm"] -.-> T1
    C -.-> I1
    C -.-> V1
```
Sources: [src/components/settings/provider-form.tsx:26-49](), [src/lib/ai/model-limits.ts:38-63]()

## Sub-Modules

Detailed documentation for specific provider implementations and the external agent system can be found in the following child pages:

### [Text & Image Providers](#4.1)
Covers the implementation of text generation for scripts and image generation for storyboard frames. Includes details on `OpenAIProvider`, `GeminiProvider`, and specialized image providers like `KlingImageProvider`.

### [Video Providers](#4.2)
Documents the asynchronous video generation pipeline. Details the polling mechanism, duration mapping for various vendors (Kling, Veo, Seedance, Wan), and multi-reference image support for temporal consistency.

### [External Agent Integration](#4.3)
Explains how the system integrates with external workflow platforms like **Bailian**, **Dify**, and **Coze**. This allows users to offload complex pipeline steps (like script parsing or character extraction) to pre-configured AI agents.

---

