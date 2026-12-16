<!-- source: DeepWiki mcp.deepwiki.com · repo jina-ai/reader · page 5 AI and LLM Integration · fetched 2026-11-19 -->

# AI and LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/common-llm/base.ts](src/services/common-llm/base.ts)
- [src/services/common-llm/registry.ts](src/services/common-llm/registry.ts)

</details>



The Jina Reader system leverages Large Language Models (LLMs) and Vision Language Models (VLMs) to enhance content extraction beyond traditional heuristic parsing. This integration allows the system to handle complex web layouts, generate high-quality Markdown, and provide accessibility through automated image captioning.

### System Overview

The AI capabilities are primarily orchestrated through specialized services that manage model selection, prompt engineering, and response parsing:
1.  **`LLMManager`**: The central registry that dynamically loads and manages LLM backends (OpenAI, Gemini, Anthropic, etc.) [src/services/common-llm/registry.ts:57-61]().
2.  **`AbstractLLM`**: The base class for all model providers, defining the unified interface for text generation and function calling [src/services/common-llm/base.ts:164-181]().
3.  **`AltTextService`**: Manages the generation of descriptive text for images found during the crawling process, ensuring that the resulting Markdown is both informative and accessible [src/services/alt-text.ts:17-18]().

### Component Interaction

The following diagram illustrates how natural language requirements (like "Summarize this page" or "Describe this image") are bridged to the internal code entities and external model providers.

**AI Service Orchestration**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Convert to Markdown'"]
        ImageQuery["'What is in this image?'"]
    end

    subgraph "Code Entity Space"
        direction TB
        LM["LmControl"]
        ATS["AltTextService"]
        MGR["LLMManager"]
        IMG["ImageInterrogationManager"]
        ALLM["AbstractLLM"]
        CVS["CanvasService"]

        LM -->|Uses| MGR
        ATS -->|Uses| IMG
        ATS -->|Processes Images| CVS
        IMG -->|Inherits Registry| MGR
        MGR -->|Resolves| ALLM
    end

    subgraph "External Model Providers"
        OpenAI["OpenAI / OpenRouter"]
        Google["Google Gemini / Vertex AI"]
        Local["ReaderLM (Local/Sideload)"]
    end

    ALLM --> OpenAI
    ALLM --> Google
    ALLM --> Local
```
Sources: [src/services/common-llm/registry.ts:57-84](), [src/services/alt-text.ts:24-31](), [src/services/common-llm/base.ts:164-181]().

---

## LLM Manager and Model Registry

The `LLMManager` serves as the central registry and factory for all language model interactions. It abstracts the differences between various providers into a unified interface.

- **Dynamic Loading**: It automatically discovers and loads model backend classes from the file system at runtime [src/services/common-llm/registry.ts:69-82]().
- **Unified Interface**: All models extend `AbstractLLM`, which provides a standardized `_run` method and supports features like function calling and streaming [src/services/common-llm/base.ts:164-188]().
- **OpenRouter Integration**: Supports dynamic model importing from OpenRouter, allowing the system to expand its model library without code changes [src/services/common-llm/registry.ts:92-142]().
- **Prompt Profiles**: Uses a `PromptProfile` system to manage complex prompts and runtime metadata [src/services/common-llm/registry.ts:10-11]().
- **JSON and Function Calling**: Provides `LLMDto` and schema generation utilities to facilitate structured data extraction via LLM function calling [src/services/common-llm/base.ts:61-104]().

For details, see [LLM Manager and Model Registry](#5.1).

Sources: [src/services/common-llm/registry.ts:57-142](), [src/services/common-llm/base.ts:164-188]().

---

## Alt-Text and Vision Language Model Service

The `AltTextService` is responsible for generating "Alt Text" for images that lack descriptive attributes in the original HTML. It uses Vision Language Models (VLMs) to "interrogate" images and produce concise captions.

- **Image Processing**: Utilizes `CanvasService` to load, resize, and normalize images (including SVG-to-PNG conversion) before interrogation [src/services/alt-text.ts:49-58]().
- **Filtering**: The service automatically filters out generic alt text (e.g., "image", "pic") [src/services/alt-text.ts:19-19]() and identifies small images like logos or tracking pixels based on dimensions [src/services/alt-text.ts:51-56]().
- **Caching and Persistence**: To minimize costs and latency, generated captions are cached in the `StorageLayer` using the `ImgAlt` model, keyed by the MD5 hash of the image URL [src/services/alt-text.ts:123-155]().
- **VLM Integration**: Primarily uses Gemini-based models (e.g., `gemini-2.0-flash-lite`) via `ImageInterrogationManager` to perform Visual Question Answering (VQA) and captioning [src/services/alt-text.ts:22-39]().

**Image Captioning Workflow**
```mermaid
sequenceDiagram
    participant S as "SnapshotFormatter"
    participant A as "AltTextService"
    participant C as "CanvasService"
    participant I as "ImageInterrogationManager"
    participant DB as "StorageLayer (ImgAlt)"

    S->>A: getAltText(imgBrief)
    A->>DB: findImageAlt(urlDigest)
    alt Cache Hit
        DB-->>A: existingAlt
    else Cache Miss
        A->>C: loadImage(src)
        C-->>A: ImageBuffer
        A->>I: interrogate(model, ImageBuffer)
        I-->>A: generatedCaption
        A->>DB: save (generatedCaption)
    end
    A-->>S: finalAltText
```
Sources: [src/services/alt-text.ts:116-163](), [src/services/alt-text.ts:47-67]().

For details, see [Alt-Text and Vision Language Model Service](#5.2).

---

