<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/web-llm-chat · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a technical overview of WebLLM Chat, a browser-based application that runs large language models (LLMs) directly in the browser using WebGPU acceleration. It covers the core architecture, key components, and data flow of the system.

For more detailed information about specific components and their interactions, see [System Architecture](#2).

## Core Architecture

WebLLM Chat is designed with privacy as a central focus, running AI models locally in the user's browser without sending data to external servers. The system supports two primary inference paths:

```mermaid
graph TD
    subgraph "Browser Environment"
        UI["User Interface"]
        Stores["State Management"]
        WebLLMClient["WebLLMClient"]
        MLCLLMClient["MLCLLMClient"]
    end
    
    subgraph "Execution Engines"
        WebGPU["WebGPU API"]
        RemoteAPI["Remote MLC-LLM API"]
    end
    
    UI <--> Stores
    Stores <--> WebLLMClient
    Stores <--> MLCLLMClient
    WebLLMClient <--> WebGPU
    MLCLLMClient <--> RemoteAPI
```

1. **Local Inference (WebLLM)**: Leverages WebGPU to run models directly in the browser
2. **Remote Inference (MLC-LLM API)**: Connects to custom model endpoints via REST API

Sources: [README.md:17-30]()

## Key Components

### State Management

The application uses Zustand for state management with several specialized stores:

```mermaid
graph TD
    subgraph "State Management System"
        ChatStore["useChatStore<br/>(Chat Sessions & Messages)"]
        ConfigStore["useAppConfig<br/>(App & Model Configuration)"]
        PromptStore["usePromptStore<br/>(Prompt Templates)"]
        TemplateStore["useTemplateStore<br/>(Chat Templates)"]
    end
    
    subgraph "UI Components"
        UI["User Interface Components"]
    end
    
    subgraph "LLM Integration"
        LLMClient["LLM Clients<br/>(WebLLM or MLC-LLM API)"]
    end
    
    UI --> ChatStore
    UI --> ConfigStore
    UI --> PromptStore
    UI --> TemplateStore
    
    ChatStore --> LLMClient
    ConfigStore --> LLMClient
```

These stores persist data to localStorage and provide a reactive source of truth for the UI components.

Sources: [README.md:17-30]()

### User Interface Components

The UI is built with React and organized into a component hierarchy:

```mermaid
graph TD
    App["App"] --> Home["Home"]
    Home --> Screen["Screen"]
    
    Screen --> SideBar["SideBar"]
    Screen --> Content["WindowContent"]
    
    SideBar --> ChatList["ChatList"]
    SideBar --> ActionBtns["Action Buttons"]
    
    Content --> ChatRoute["Chat Route"]
    Content --> SettingsRoute["Settings Route"]
    Content --> TemplatesRoute["Templates Route"]
    
    ChatRoute --> Chat["Chat Component"]
    Chat --> MessageList["Message List"]
    Chat --> InputPanel["Input Panel"]
```

For more information about the user interface, see [User Interface](#4).

Sources: [README.md:25-26]()

### Model Integration

WebLLM Chat supports two model client types, each with its own implementation:

```mermaid
graph TD
    subgraph "Model Client Types"
        WebLLM["WebLLM (In-Browser)"]
        MLCLLM["MLC-LLM API (Remote)"]
    end
    
    subgraph "WebLLM Implementation"
        WebLLM --> ServiceWorker["Service Worker Engine"]
        WebLLM --> WebWorker["Web Worker Engine"]
        
        ServiceWorker --> WebGPU["WebGPU API"]
        WebWorker --> ModelInference["Model Inference"]
    end
    
    subgraph "MLC-LLM Implementation"
        MLCLLM --> RESTClient["REST API Client"]
        RESTClient --> EndpointURL["Custom Endpoint URL"]
    end
    
    subgraph "Model Configuration"
        ModelConfig["ModelConfig"]
        ModelConfig --> Temperature["Temperature"]
        ModelConfig --> TopP["Top P"]
        ModelConfig --> MaxTokens["Max Tokens"]
        ModelConfig --> ContextWindow["Context Window Size"]
    end
    
    ModelSelection["Model Selection UI"] --> ModelConfig
    ModelSelection --> WebLLM
    ModelSelection --> MLCLLM
```

For more details on LLM integration, see [LLM Integration](#5).

Sources: [README.md:22-28]()

## Chat Processing Flow

When a user sends a message, the following sequence occurs:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Chat UI"
    participant Store as "useChatStore"
    participant Client as "LLM Client"
    participant Model as "LLM Engine"
    
    User->>UI: Enter message
    UI->>Store: onUserInput(content, llm, images?)
    Store->>Store: Generate user ChatMessage
    Store->>Store: Generate initial bot ChatMessage
    Store->>Store: getMessagesWithMemory()
    Note right of Store: Combines system prompts, memory, and recent messages
    Store->>Client: chat(messages, config)
    Client->>Model: Process request
    
    loop For each token
        Model-->>Client: Stream response token
        Client-->>Store: Update via onUpdate callback
        Store-->>UI: Update UI with partial response
    end
    
    Model-->>Client: Complete response
    Client-->>Store: Call onFinish with final content
    Store->>Store: Update message statistics
    Store->>Store: Conditionally summarize chat
    Store-->>UI: Display final message
```

Sources: [README.md:23-25]()

## Key Features

WebLLM Chat offers several distinguishing features:

| Feature | Description |
|---------|-------------|
| **Browser-Native AI** | Runs LLMs directly in the browser using WebGPU acceleration without server-side processing |
| **Privacy-Focused** | Data and conversations never leave the user's device |
| **Offline Capability** | Functions completely offline after initial model download |
| **Vision Model Support** | Upload and process images with vision-capable models |
| **Custom Models** | Connect to any custom language model through MLC-LLM REST API |
| **User-Friendly Interface** | Markdown support, dark mode, and responsive design |
| **Open Source** | Fully customizable, open-source framework |

Sources: [README.md:21-30]()

## Built-in Models

WebLLM Chat natively supports a range of WebLLM built-in models including Llama 2, Mistral, Vicuna, and other popular open-source models with various parameter sizes (7B, 13B, etc.).

For custom model integration, users can:
1. Compile models into MLC format
2. Host them via MLC-LLM REST API
3. Connect to them through the WebLLM Chat settings panel

Sources: [README.md:33-45]()

This overview provides the technical foundation for understanding the WebLLM Chat system. For more detailed information on specific components, refer to the corresponding documentation sections.

---

