<!-- source: DeepWiki mcp.deepwiki.com · repo codexu/note-gen · page 4 AI Integration · fetched 2026-11-19 -->

# AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/ai.rs](src-tauri/src/ai.rs)
- [src/app/core/setting/ai/create.tsx](src/app/core/setting/ai/create.tsx)
- [src/app/core/setting/ai/model-card.tsx](src/app/core/setting/ai/model-card.tsx)
- [src/app/core/setting/ai/modelSelect.tsx](src/app/core/setting/ai/modelSelect.tsx)
- [src/app/core/setting/ai/page.tsx](src/app/core/setting/ai/page.tsx)
- [src/app/core/setting/config.tsx](src/app/core/setting/config.tsx)
- [src/app/core/setting/page.tsx](src/app/core/setting/page.tsx)
- [src/lib/ai/chat.ts](src/lib/ai/chat.ts)
- [src/lib/ai/completion.ts](src/lib/ai/completion.ts)
- [src/lib/ai/embedding.ts](src/lib/ai/embedding.ts)
- [src/lib/ai/placeholder.ts](src/lib/ai/placeholder.ts)
- [src/lib/ai/provider-templates-runtime.ts](src/lib/ai/provider-templates-runtime.ts)
- [src/lib/ai/utils.ts](src/lib/ai/utils.ts)
- [src/lib/audio.ts](src/lib/audio.ts)

</details>



NoteGen implements a comprehensive AI system with multiple specialized models and advanced capabilities including Retrieval Augmented Generation (RAG) and Agentic tool calling. The AI integration spans across recording, writing, and search functions to provide intelligent assistance throughout the knowledge management workflow.

## Overview

The AI integration uses a multi-model architecture where specialized models handle specific tasks—from basic chat conversations to semantic search and multi-modal content generation. This design optimizes performance by using the most appropriate model for each specific use case.

### AI System Architecture

```mermaid
graph TD
    subgraph "User Interfaces (Natural Language Space)"
        UI_CHAT["Chat Interface"]
        UI_EDITOR["Markdown Editor"]
        UI_RECORD["Mark System"]
    end

    subgraph "AI Service Layer (Code Entity Space)"
        FETCH["fetchAi / fetchAiStream"]
        CLIENT["createOpenAIClient"]
        TAURI_CLIENT["invokeAiJson / invokeAiBinary"]
        UTILS["getAISettings / prepareMessages"]
    end

    subgraph "Specialized Model Configurations"
        MODEL_CHAT["primaryModel (Chat/General)"]
        MODEL_EMBED["embeddingModel (RAG)"] 
        MODEL_RERANK["rerankingModel (Search)"]
        MODEL_TTS["audioModel (TTS)"]
        MODEL_STT["sttModel (STT)"]
        MODEL_INSP["inspirationModel (Placeholders)"]
    end

    subgraph "External Providers"
        OPENAI["OpenAI / ChatGPT"]
        GEMINI["Google Gemini"]
        OLLAMA["Ollama (Local)"]
        OTHERS["SiliconFlow, Anthropic, etc."]
    end

    UI_CHAT --> UTILS
    UI_EDITOR --> UTILS
    UI_RECORD --> UTILS

    UTILS --> FETCH
    FETCH --> CLIENT
    CLIENT --> TAURI_CLIENT
    
    TAURI_CLIENT --> OPENAI
    TAURI_CLIENT --> GEMINI
    TAURI_CLIENT --> OLLAMA
    
    MODEL_CHAT -.-> FETCH
    MODEL_EMBED -.-> FETCH
    MODEL_RERANK -.-> FETCH
    MODEL_TTS -.-> FETCH
```

Sources: [src/lib/ai/chat.ts:10-63](), [src/lib/ai/utils.ts:33-79](), [src/lib/ai/tauri-client.ts:1-20](), [src/app/core/setting/config.tsx:108-139]()

## AI Service Architecture

The system supports a wide range of providers through an OpenAI-compatible interface. It allows users to define multiple `AiConfig` profiles, each containing a list of `ModelConfig` objects.

*   **Multi-Provider Support**: Built-in templates for OpenAI, Gemini, Ollama, and LM Studio [src/app/core/setting/config.tsx:149-176]().
*   **Model Selection**: Users can assign specific models from any provider to specialized roles (Chat, Embedding, TTS, etc.) [src/lib/ai/utils.ts:33-79]().
*   **Tauri-Backend Requests**: To bypass CORS and handle binary data (like TTS audio), AI requests are routed through a specialized Tauri-based HTTP client [src/lib/ai/tauri-client.ts:1-50]().

For details, see [AI Service Architecture](#4.1).

Sources: [src/app/core/setting/config.tsx:110-139](), [src/lib/ai/tauri-client.ts:1-50](), [src/app/core/setting/ai/page.tsx:33-137]()

## Context System and RAG

NoteGen enhances AI accuracy through a sophisticated context assembly pipeline that bridges user data with LLM prompts.

*   **Memory Context**: The system automatically retrieves relevant user memories and preferences using `contextLoader.getContextForQuery` and injects them into the system prompt [src/lib/ai/utils.ts:180-203]().
*   **RAG Pipeline**: Utilizes an `embeddingModel` to vectorize content and a `rerankingModel` to refine search results before they are provided as context [src/lib/ai/embedding.ts:149-202]().
*   **Multi-modal Context**: Supports image-to-text by converting local file paths to base64 and attaching them to the message payload [src/lib/ai/chat.ts:88-123]().

For details, see [Context System and RAG](#4.2).

Sources: [src/lib/ai/utils.ts:170-239](), [src/lib/ai/embedding.ts:149-258](), [src/lib/ai/chat.ts:88-123]()

## AI Features

The application leverages AI across three main functional areas:

### Core Capabilities
| Feature | Implementation | Code Reference |
|---------|----------------|----------------|
| **Chat & Tools** | Supports streaming responses and MCP (Model Context Protocol) tool calling. | [src/lib/ai/chat.ts:53-63]() |
| **Voice (TTS/STT)** | Converts text to speech via AI models or system API; transcribes audio to text. | [src/lib/audio.ts:83-157]() |
| **Smart UI** | Generates dynamic input placeholders and "Quick Prompts" based on current context. | [src/lib/ai/placeholder.ts:44-98]() |
| **Editor Tools** | Provides inline text completion and streaming "continue writing" features. | [src/lib/ai/completion.ts:24-76]() |

### AI Feature Workflow

```mermaid
graph LR
    subgraph "Input Processing"
        USER_TEXT["User Query"]
        IMAGE_DATA["Image/Screenshot"]
        AUDIO_BLOB["Voice Recording"]
    end

    subgraph "Feature Controllers"
        direction TB
        CHAT_STREAM["fetchAiStream"]
        TTS_PROC["fetchAudioSpeech"]
        STT_PROC["invokeAiMultipart (STT)"]
        VLM_PROC["convertImageToBase64"]
    end

    subgraph "Output"
        TEXT_RESP["Streaming Markdown"]
        AUDIO_OUT["AudioBuffer Playback"]
        TOOL_CALL["MCP Tool Execution"]
    end

    USER_TEXT --> CHAT_STREAM
    IMAGE_DATA --> VLM_PROC
    VLM_PROC --> CHAT_STREAM
    AUDIO_BLOB --> STT_PROC
    STT_PROC --> USER_TEXT
    
    CHAT_STREAM --> TEXT_RESP
    CHAT_STREAM --> TOOL_CALL
    TEXT_RESP --> TTS_PROC
    TTS_PROC --> AUDIO_OUT
```

For details, see [AI Features](#4.3).

Sources: [src/lib/ai/chat.ts:53-230](), [src/lib/audio.ts:83-261](), [src/lib/ai/placeholder.ts:44-100](), [src/lib/ai/completion.ts:24-133]()

## Child Pages
- [AI Service Architecture](#4.1) — Detailed model configuration, provider templates, and the Tauri-based AI client.
- [Context System and RAG](#4.2) — Deep dive into embedding generation, reranking, and memory injection.
- [AI Features](#4.3) — Implementation details for Agent mode, MCP servers, TTS/STT, and editor extensions.

---

