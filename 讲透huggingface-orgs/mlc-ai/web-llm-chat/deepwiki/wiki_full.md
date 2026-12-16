# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/client/api.ts](app/client/api.ts)
- [app/client/webllm.ts](app/client/webllm.ts)
- [app/components/home.tsx](app/components/home.tsx)
- [app/components/settings.tsx](app/components/settings.tsx)
- [app/config/build.ts](app/config/build.ts)
- [app/config/client.ts](app/config/client.ts)
- [app/layout.tsx](app/layout.tsx)
- [app/store/chat.ts](app/store/chat.ts)
- [next.config.mjs](next.config.mjs)

</details>



This document provides a comprehensive overview of the WebLLM Chat system architecture, explaining how different components interact to enable fully browser-based LLM inference. It covers the core architectural design, data flow patterns, state management approach, and integration mechanisms with language models.

For details on specific subsystems, refer to [Core Components](#2.1) and [State Management](#2.2).

## High-Level Architecture

WebLLM Chat is designed as a client-side application that runs entirely in the web browser. It leverages WebGPU for local LLM inference and can optionally connect to remote MLC-LLM API endpoints.

```mermaid
graph TD
    subgraph "Browser Client"
        UI["User Interface Components"]
        Router["React Router"]
        StateStores["Zustand State Stores"]
        WebLLMClient["WebLLM Client"]
        MLCLLMClient["MLC-LLM API Client"]
        
        UI <--> Router
        UI <--> StateStores
        StateStores <--> WebLLMClient
        StateStores <--> MLCLLMClient
    end
    
    WebLLMClient --> WebGPUInterface["WebGPU Interface"]
    WebGPUInterface --> LocalInference["Local LLM Inference"]
    
    MLCLLMClient --> RemoteEndpoint["Remote MLC-LLM API"]
    RemoteEndpoint --> RemoteInference["Remote LLM Inference"]
```

Sources: [app/components/home.tsx:39-369](), [README.md:17-31]()

The architecture follows a client-side approach with these key characteristics:

- **Browser-Native Processing**: All computation happens directly in the browser
- **Dual LLM Integration Paths**: Local (WebLLM) or remote (MLC-LLM API) inference
- **State Management**: Centralized stores for application state
- **Component-Based UI**: React components for the user interface

## Core Components

The system consists of several interconnected components that work together to provide a cohesive user experience.

```mermaid
graph TD
    subgraph "Client Architecture"
        HomeComponent["Home Component\n(Entry Point)"]
        
        subgraph "LLM Clients"
            WebLLMContext["WebLLM Context"]
            MLCLLMContext["MLC-LLM Context"]
            WebLLMClient["WebLLM Client\n(Local Inference)"]
            MLCLLMClient["MLC-LLM Client\n(Remote Inference)"]
            
            WebLLMContext --> WebLLMClient
            MLCLLMContext --> MLCLLMClient
        end
        
        subgraph "State Management"
            ChatStore["useChatStore"]
            ConfigStore["useAppConfig"]
            PromptStore["usePromptStore"]
            TemplateStore["useTemplateStore"]
        end
        
        subgraph "UI Components"
            Screen["Screen Component"]
            SideBar["SideBar Component"]
            WindowContent["WindowContent"]
            ChatRoute["Chat Route"]
            SettingsRoute["Settings Route"]
            TemplatesRoute["Templates Route"]
        end
        
        HomeComponent --> WebLLMContext
        HomeComponent --> MLCLLMContext
        HomeComponent --> Screen
        
        Screen --> SideBar
        Screen --> WindowContent
        
        WindowContent --> ChatRoute
        WindowContent --> SettingsRoute
        WindowContent --> TemplatesRoute
    end
```

Sources: [app/components/home.tsx:338-369](), [app/store/chat.ts:135-682]()

### Component Details

| Component | Description | Responsibility |
|-----------|-------------|----------------|
| `Home` | Main entry point | Sets up context providers, router, and initializes LLM clients |
| `WebLLMApi` | WebLLM client implementation | Handles local LLM inference via WebGPU |
| `MlcLLMApi` | MLC-LLM API client | Connects to remote inference endpoints |
| `useChatStore` | Chat state store | Manages chat sessions, messages, and LLM interactions |
| `useAppConfig` | Configuration store | Stores app and model configuration |
| `Screen` | Main UI container | Houses sidebar and content area |

Sources: [app/components/home.tsx:338-369](), [app/client/webllm.ts:36-224]()

## Data Flow

The system follows a unidirectional data flow pattern for processing user inputs and generating responses.

```mermaid
sequenceDiagram
    participant User
    participant UI as "UI Components"
    participant ChatStore as "useChatStore"
    participant LLMClient as "LLM Client (WebLLM/MLC-LLM)"
    participant Model as "Language Model"
    
    User->>UI: Enter message
    UI->>ChatStore: onUserInput(content, llm, images?)
    
    ChatStore->>ChatStore: Create user message
    ChatStore->>ChatStore: Create initial bot message
    ChatStore->>ChatStore: getMessagesWithMemory()
    Note right of ChatStore: Combines system prompts, memory, and recent messages
    
    ChatStore->>LLMClient: chat(messages, config)
    LLMClient->>Model: Process request
    
    loop For each token
        Model-->>LLMClient: Stream response token
        LLMClient-->>ChatStore: Update via onUpdate callback
        ChatStore-->>UI: Update UI with partial response
    end
    
    Model-->>LLMClient: Complete response
    LLMClient-->>ChatStore: Call onFinish with final content
    ChatStore->>ChatStore: Update message statistics
    ChatStore->>ChatStore: Conditionally summarize chat
    ChatStore-->>UI: Display final message
```

Sources: [app/store/chat.ts:283-388](), [app/client/webllm.ts:84-139]()

### Message Processing Workflow

1. **User Input**: The process begins when a user submits a message
2. **Template Processing**: The input is processed through templates if enabled
3. **Context Building**: The system builds context by combining:
   - System prompts (if enabled)
   - Long-term memory (chat summarization)
   - In-context prompts
   - Recent message history
4. **LLM Processing**: The context is sent to the LLM for processing
5. **Streaming Response**: The response is streamed back and displayed incrementally
6. **Post-Processing**: After completion, the response may trigger summarization for long-term memory

Sources: [app/store/chat.ts:403-487](), [app/store/chat.ts:508-634]()

## State Management Architecture

WebLLM Chat uses Zustand for state management, with multiple specialized stores for different concerns.

```mermaid
graph TD
    subgraph "State Management System"
        ChatStore["useChatStore\n(Chat Sessions & Messages)"]
        ConfigStore["useAppConfig\n(App & Model Configuration)"]
        PromptStore["usePromptStore\n(Prompt Templates)"]
        TemplateStore["useTemplateStore\n(Chat Templates)"]
        
        ConfigStore -->|"Provides model settings"| ChatStore
        ChatStore -->|"Uses templates from"| TemplateStore
        ChatStore -->|"Uses prompts from"| PromptStore
    end
    
    subgraph "Storage"
        LocalStorage["Browser LocalStorage"]
    end
    
    subgraph "UI Components"
        ChatUI["Chat Interface"]
        SettingsUI["Settings Interface"]
        TemplatesUI["Templates Interface"]
    end
    
    ChatStore <-->|"Persists/loads data"| LocalStorage
    ConfigStore <-->|"Persists/loads data"| LocalStorage
    PromptStore <-->|"Persists/loads data"| LocalStorage
    TemplateStore <-->|"Persists/loads data"| LocalStorage
    
    ChatUI <-->|"Reads/updates"| ChatStore
    SettingsUI <-->|"Reads/updates"| ConfigStore
    TemplatesUI <-->|"Reads/updates"| TemplateStore
    ChatUI <-->|"Uses"| PromptStore
```

Sources: [app/store/chat.ts:135-682]()

### State Stores

| Store | Purpose | Key Functions |
|-------|---------|--------------|
| `useChatStore` | Manages chat sessions and messages | `onUserInput`, `getMessagesWithMemory`, `summarizeSession` |
| `useAppConfig` | Stores application and model configuration | `update`, `resetConfig`, `setModels` |
| `usePromptStore` | Manages prompt templates | `get`, `add`, `update`, `remove` |
| `useTemplateStore` | Manages chat context templates | `get`, `add`, `update`, `remove` |

Sources: [app/store/chat.ts:145-681]()

## LLM Integration

The system supports two primary methods of LLM integration:

1. **WebLLM Client**: For in-browser inference using WebGPU
2. **MLC-LLM API Client**: For connecting to remote inference endpoints

```mermaid
graph TD
    subgraph "LLM Integration"
        LLMApi["LLMApi Interface"]
        
        WebLLMApi["WebLLMApi Class"]
        MLCLLMApi["MlcLLMApi Class"]
        
        LLMApi -->|"Implemented by"| WebLLMApi
        LLMApi -->|"Implemented by"| MLCLLMApi
        
        subgraph "WebLLM Implementation"
            WebLLMHandler["WebLLMHandler Type"]
            ServiceWorkerHandler["ServiceWorkerWebLLMHandler"]
            WebWorkerHandler["WebWorkerWebLLMHandler"]
            
            WebLLMHandler -->|"Variant"| ServiceWorkerHandler
            WebLLMHandler -->|"Variant"| WebWorkerHandler
            
            ServiceWorkerHandler -->|"Uses"| ServiceWorkerEngine["ServiceWorkerMLCEngine"]
            WebWorkerHandler -->|"Uses"| WebWorkerEngine["WebWorkerMLCEngine"]
        end
        
        WebLLMApi -->|"Contains"| WebLLMHandler
    end
    
    subgraph "Client Usage"
        HomeComponent["Home Component"]
        ChatStore["useChatStore"]
        
        HomeComponent -->|"Initializes"| WebLLMApi
        HomeComponent -->|"Initializes"| MLCLLMApi
        HomeComponent -->|"Provides via context"| WebLLMContext["WebLLMContext"]
        HomeComponent -->|"Provides via context"| MLCLLMContext["MLCLLMContext"]
        
        ChatStore -->|"Uses"| WebLLMContext
        ChatStore -->|"Uses"| MLCLLMContext
    end
```

Sources: [app/client/webllm.ts:21-224](), [app/client/api.ts:72-76](), [app/components/home.tsx:164-254]()

### WebLLM Client Initialization

The WebLLM client initialization involves several steps:

1. **Engine Selection**: The system attempts to use Service Worker for WebGPU access, falling back to Web Worker if necessary
2. **WebGPU Availability Check**: Checks for WebGPU support in the browser
3. **Model Loading**: Loads the selected model based on configuration
4. **Inference Setup**: Prepares the environment for inference

The initialization process is handled in the `Home` component:

```typescript
// From app/components/home.tsx
const { webllm, isWebllmActive } = useWebLLM();
const mlcllm = useMlcLLM();
```

Sources: [app/components/home.tsx:164-265](), [app/client/webllm.ts:72-82]()

## Chat Processing Architecture

The chat processing workflow integrates user messages with LLM responses through a structured pipeline.

```mermaid
graph TD
    subgraph "Chat Processing Pipeline"
        UserInput["User Input"]
        TemplateProcessing["Template Processing"]
        MessageCreation["Message Creation"]
        ContextBuilding["Context Building"]
        LLMRequest["LLM Request"]
        ResponseProcessing["Response Processing"]
        UIUpdate["UI Update"]
        
        UserInput -->|"1. User sends message"| TemplateProcessing
        TemplateProcessing -->|"2. Apply input template"| MessageCreation
        MessageCreation -->|"3. Create user & bot messages"| ContextBuilding
        ContextBuilding -->|"4. Gather context & history"| LLMRequest
        LLMRequest -->|"5. Send to LLM"| ResponseProcessing
        ResponseProcessing -->|"6. Stream tokens"| UIUpdate
        ResponseProcessing -->|"7. Trigger summarization"| ContextBuilding
    end
    
    subgraph "Key Functions"
        OnUserInput["onUserInput()"]
        GetMessagesWithMemory["getMessagesWithMemory()"]
        ChatCompletion["chatCompletion()"]
        SummarizeSession["summarizeSession()"]
        
        OnUserInput -.->|"Implements"| TemplateProcessing
        OnUserInput -.->|"Implements"| MessageCreation
        GetMessagesWithMemory -.->|"Implements"| ContextBuilding
        ChatCompletion -.->|"Implements"| LLMRequest
        ChatCompletion -.->|"Implements"| ResponseProcessing
        SummarizeSession -.->|"Implements"| ContextBuilding
    end
```

Sources: [app/store/chat.ts:283-388](), [app/store/chat.ts:508-634]()

### Message Context Assembly

A critical aspect of the system is how it assembles the context for each LLM request:

1. **System Prompts**: Optional global system instructions
2. **Long-term Memory**: Summarized chat history when available
3. **In-context Prompts**: Template-specific context
4. **Recent Messages**: Latest conversation turns
5. **Current Input**: The user's newest message

This assembly is performed by the `getMessagesWithMemory` function in the chat store.

Sources: [app/store/chat.ts:403-487]()

## Security and Privacy Architecture

WebLLM Chat prioritizes privacy by processing all data locally in the browser. This is facilitated through several key mechanisms:

1. **Content Security Policy**: Strict CSP headers limit external connections
2. **Local Model Execution**: Models run directly in the browser using WebGPU
3. **Local Storage**: All chat data is stored in the browser's local storage

```mermaid
graph TD
    subgraph "Security Architecture"
        CSP["Content Security Policy"]
        LocalProcessing["Local Processing"]
        LocalStorage["Local Storage"]
        WebGPU["WebGPU Acceleration"]
        
        CSP -->|"Restricts"| ResourceLoading["Resource Loading"]
        LocalProcessing -->|"Ensures"| DataPrivacy["Data Privacy"]
        LocalStorage -->|"Keeps"| ChatData["Chat Data Local"]
        WebGPU -->|"Enables"| EfficientInference["Efficient Local Inference"]
    end
```

Sources: [app/layout.tsx:27-40](), [next.config.mjs:9-22]()

The Content Security Policy is defined in both the layout component and the Next.js configuration:

```typescript
// From app/layout.tsx
const cspHeader = `
    default-src 'self';
    script-src 'self' 'unsafe-eval' 'unsafe-inline';
    worker-src 'self';
    connect-src 'self' blob: data: https: http:;
    style-src 'self' 'unsafe-inline';
    img-src 'self' blob: data: https:;
    font-src 'self';
    object-src 'none';
    base-uri 'self';
    form-action 'self';
    frame-ancestors 'none';
    upgrade-insecure-requests;
`;
```

Sources: [app/layout.tsx:27-40](), [next.config.mjs:9-22]()

## Component Hierarchy

The application's component hierarchy organizes the user interface in a structured manner.

```mermaid
graph TD
    subgraph "Component Hierarchy"
        App["App (Root)"]
        Home["Home Component"]
        Router["React Router"]
        Screen["Screen Component"]
        
        App --> Home
        Home --> Router
        Router --> Screen
        
        Screen --> SideBar["SideBar Component"]
        Screen --> WindowContent["WindowContent"]
        
        SideBar --> ChatList["ChatList Component"]
        SideBar --> ActionButtons["Action Buttons"]
        
        WindowContent --> Routes["Routes"]
        Routes --> ChatRoute["Chat Route"]
        Routes --> SettingsRoute["Settings Route"]
        Routes --> TemplatesRoute["Templates Route"]
        
        ChatRoute --> Chat["Chat Component"]
        SettingsRoute --> Settings["Settings Component"]
        TemplatesRoute --> TemplatePage["Template Component"]
    end
```

Sources: [app/components/home.tsx:139-161]()

This hierarchical organization allows for:

1. **Route-based Content**: Different content based on the current route
2. **Shared UI Elements**: Consistent sidebar across routes
3. **Context Providers**: LLM clients available throughout the component tree

## Deployment Architecture

WebLLM Chat supports two primary deployment methods:

1. **Next.js App**: Deployed as a standard Next.js application
2. **Static Export**: Built as a static site for platform-independent hosting

The system also includes service worker integration for offline capabilities and WebGPU acceleration.

```mermaid
graph TD
    subgraph "Deployment Options"
        NextJSBuild["Next.js Build"]
        StaticExport["Static Export"]
        
        NextJSBuild -->|"yarn build"| ServerDeployment["Server Deployment"]
        StaticExport -->|"yarn export"| StaticHosting["Static Hosting"]
    end
    
    subgraph "Serwist Integration"
        ServiceWorker["Service Worker"]
        WebGPUAccess["WebGPU Access"]
        OfflineSupport["Offline Support"]
        
        ServiceWorker --> WebGPUAccess
        ServiceWorker --> OfflineSupport
    end
```

Sources: [next.config.mjs:24-101](), [README.md:59-68]()

## Conclusion

The WebLLM Chat architecture demonstrates a sophisticated approach to browser-based LLM applications. By leveraging WebGPU for local inference, maintaining a clean component architecture, and implementing robust state management, the system provides a private, responsive chat experience without server dependence.

Key architectural strengths include:

1. **Privacy-First Design**: All processing happens locally
2. **Flexible LLM Integration**: Supports both local and remote inference
3. **State Management**: Robust state management with Zustand
4. **Component Architecture**: Clean separation of concerns

This architecture enables WebLLM Chat to deliver a powerful AI chat experience directly in the browser, ensuring user privacy and providing offline capabilities.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/chat-list.tsx](app/components/chat-list.tsx)
- [app/components/chat.module.scss](app/components/chat.module.scss)
- [app/components/chat.tsx](app/components/chat.tsx)
- [app/components/home.module.scss](app/components/home.module.scss)
- [app/components/home.tsx](app/components/home.tsx)
- [app/components/settings.tsx](app/components/settings.tsx)
- [app/components/sidebar.tsx](app/components/sidebar.tsx)
- [app/components/ui-lib.module.scss](app/components/ui-lib.module.scss)
- [app/components/ui-lib.tsx](app/components/ui-lib.tsx)
- [app/styles/globals.scss](app/styles/globals.scss)

</details>



This document provides a comprehensive overview of the core architectural components that form the WebLLM Chat application. It explains the primary building blocks of the system and how they interact to enable in-browser inference with large language models. For details on the state management system specifically, see [State Management](#2.2).

## System Architecture Overview

The WebLLM Chat application is built around a modular architecture that enables running large language models directly in the browser or connecting to remote endpoints. The core components can be visualized as follows:

```mermaid
graph TD
    subgraph "UI Components"
        Home["Home Component"]
        Screen["Screen Component"]
        Chat["Chat Component"]
        SideBar["SideBar Component"]
        Settings["Settings Component"]
    end

    subgraph "Context Providers"
        WebLLMCtx["WebLLMContext"]
        MLCLLMCtx["MLCLLMContext"]
    end

    subgraph "Model Clients"
        WebLLM["WebLLMApi"]
        MLCLLM["MlcLLMApi"]
    end
    
    subgraph "State Management"
        ChatStore["useChatStore"]
        AppConfig["useAppConfig"]
        PromptStore["usePromptStore"]
        TemplateStore["useTemplateStore"]
    end

    Home --> Screen
    Screen --> SideBar
    Screen --> Chat
    Screen --> Settings

    Home --> WebLLMCtx
    Home --> MLCLLMCtx
    
    WebLLMCtx --> WebLLM
    MLCLLMCtx --> MLCLLM
    
    Chat --> ChatStore
    Chat --> AppConfig
    Settings --> AppConfig
```

Sources:
- [app/components/home.tsx:358-366]()
- [app/components/home.tsx:164-254]()
- [app/components/home.tsx:256-265]()

## Entry Point and Provider Structure

The application entry point is the `Home` component, which initializes the WebLLM and MLCLLM clients and provides them to the rest of the application through React Context. This creates the foundation for model inference throughout the application.

```mermaid
flowchart TD
    subgraph "Application Bootstrap"
        Home["Home Component"]
        ErrorBoundary["ErrorBoundary"]
        WebLLMInit["WebLLM Initialization"]
        MLCLLMInit["MLCLLM Initialization"]
        Router["Router"]
        
        HomeComp["Screen Component"]
    end
    
    Home --> ErrorBoundary
    ErrorBoundary --> Router
    Home --> WebLLMInit
    Home --> MLCLLMInit
    Router --> HomeComp
    
    WebLLMInit -- "Context.Provider" --> WebLLMCtx["WebLLMContext"]
    MLCLLMInit -- "Context.Provider" --> MLCLLMCtx["MLCLLMContext"]
    
    WebLLMCtx --> HomeComp
    MLCLLMCtx --> HomeComp
```

Sources:
- [app/components/home.tsx:338-369]()
- [app/components/home.tsx:128-162]()

The `Home` component is responsible for:

1. Initializing the WebLLM client, preferring ServiceWorker if available, with WebWorker as fallback
2. Setting up the MLCLLM API client for remote endpoints
3. Providing these clients to the application via React Context
4. Rendering the main application components inside the context providers
5. Managing theme switching and internationalization

## UI Component Hierarchy

The WebLLM Chat UI is organized in a hierarchical structure with the Screen component as the main container. The screen component manages the layout and routing between different views.

```mermaid
graph TD
    subgraph "Screen Component"
        SideBar["SideBar"]
        WindowContent["WindowContent"]
        
        subgraph "Routes"
            ChatRoute["Path.Chat"]
            SettingsRoute["Path.Settings"]
            TemplatesRoute["Path.Templates"]
        end
    end
    
    SideBar --> ChatList["ChatList Component"]
    WindowContent --> Routes
    
    ChatRoute --> ChatComponent["Chat Component"]
    SettingsRoute --> SettingsComponent["Settings Component"]
    TemplatesRoute --> TemplateComponent["Template Component"]
    
    ChatComponent --> ChatBody["ChatBody"]
    ChatComponent --> InputPanel["InputPanel"]
    ChatComponent --> ChatActions["ChatActions"]
    
    InputPanel --> PromptHints["PromptHints"]
    
    style SideBar fill:#f5f5f5
    style ChatComponent fill:#f5f5f5
    style SettingsComponent fill:#f5f5f5
```

Sources:
- [app/components/home.tsx:128-162]()
- [app/components/chat.tsx:568-1042]()
- [app/components/settings.tsx:232-571]()

The Screen component renders:

1. **SideBar**: Contains chat history and navigation actions
2. **WindowContent**: Main content area that renders different components based on the current route:
   - Chat component for conversation interface
   - Settings component for application configuration
   - Template component for managing prompt templates

## Chat Component Structure

The Chat component is the most complex UI component, handling user interactions with the language model:

```mermaid
graph TD
    subgraph "Chat Component"
        Header["Chat Header"]
        ChatBody["Chat Body"]
        InputPanel["Input Panel"]
        
        subgraph "Message Rendering"
            SystemMessages["System Messages"]
            UserMessages["User Messages"]
            AssistantMessages["Assistant Messages"]
            ClearContextDivider["Clear Context Divider"]
        end
        
        subgraph "Input Handling"
            TextArea["Chat Input"]
            Actions["Chat Actions"]
            PromptHints["Prompt Hints"]
            AttachImages["Attach Images"]
        end
    end
    
    ChatBody --> MessageRendering
    MessageRendering --> SystemMessages
    MessageRendering --> UserMessages
    MessageRendering --> AssistantMessages
    MessageRendering --> ClearContextDivider
    
    InputPanel --> InputHandling
    InputHandling --> TextArea
    InputHandling --> Actions
    InputHandling --> PromptHints
    InputHandling --> AttachImages
    
    Header --> Title["Chat Title"]
    Header --> SessionActions["Session Actions"]
```

Sources:
- [app/components/chat.tsx:568-1042]()
- [app/components/chat.tsx:95-107]()
- [app/components/chat.tsx:243-288]()
- [app/components/chat.tsx:290-361]()

## Model Client Integration

The application supports two types of model clients: WebLLM for in-browser inference and MLCLLM API for remote inference. The model integration is handled through a flexible architecture that enables switching between these approaches.

```mermaid
graph TD
    subgraph "Model Client Infrastructure"
        ModelClientEnum["ModelClient Enum"]
        WebLLMApi["WebLLMApi Class"]
        MlcLLMApi["MlcLLMApi Class"]
        
        WebLLMCtx["WebLLMContext"]
        MLCLLMCtx["MLCLLMContext"]
        
        ModelSelection["Model Selection in AppConfig"]
    end
    
    subgraph "Engine Types"
        ServiceWorker["ServiceWorker Engine"]
        WebWorker["WebWorker Engine"]
        RemoteAPI["Remote API Client"]
    end
    
    ModelClientEnum --> |"WEBLLM"| WebLLMApi
    ModelClientEnum --> |"MLCLLM_API"| MlcLLMApi
    
    WebLLMApi --> |"type: serviceWorker"| ServiceWorker
    WebLLMApi --> |"type: webWorker"| WebWorker
    MlcLLMApi --> RemoteAPI
    
    WebLLMCtx --> WebLLMApi
    MLCLLMCtx --> MlcLLMApi
    
    ModelSelection --> |"controls which client is used"| ModelClientEnum
```

Sources:
- [app/components/home.tsx:164-254]()
- [app/components/home.tsx:256-265]()
- [app/components/chat.tsx:600-604]()

The model client integration is notable for its flexibility:

1. **WebLLM Client**:
   - Provides in-browser inference via WebGPU
   - Uses ServiceWorker for better performance if available
   - Falls back to WebWorker if ServiceWorker is unavailable or lacks WebGPU support
   - Handles model loading, tokenization, and inference

2. **MLCLLM API Client**:
   - Connects to remote endpoints for inference
   - Handles API communication and response streaming
   - Useful when devices lack WebGPU support or for accessing more powerful models

## Data Flow in Chat Interactions

Understanding how data flows through the application during chat interactions helps illustrate the relationships between components:

```mermaid
sequenceDiagram
    participant User as "User"
    participant UI as "Chat Component"
    participant Store as "useChatStore"
    participant Context as "ModelContext"
    participant Client as "Model Client"
    
    User->>UI: Enter message
    UI->>Store: onUserInput(message, llm, images?)
    Store->>Store: createMessage (user)
    Store->>Store: createMessage (assistant, initial)
    
    Store->>Store: getMessagesWithMemory()
    Note right of Store: Combines system prompts, chat history, and user input
    
    Store->>Client: chat(messages, config)
    
    Client-->>Store: streaming response (token by token)
    Store-->>UI: update UI with streaming response
    
    Client-->>Store: completion callback
    Store->>Store: Update message statistics
    Store->>Store: Conditionally summarize chat
    Store-->>UI: Display complete message
```

Sources:
- [app/components/chat.tsx:673-693]()
- [app/components/chat.tsx:713-716]()

## Core UI Components

The application leverages several reusable UI components that are used throughout the interface:

### Modal System

The modal system provides a flexible way to display dialogs, confirmations, and input prompts.

```mermaid
graph TD
    subgraph "Modal System"
        Modal["Modal Component"]
        showModal["showModal Function"]
        showConfirm["showConfirm Function"]
        showPrompt["showPrompt Function"]
    end
    
    Modal --> |"renders"| ModalHeader["Header"]
    Modal --> |"renders"| ModalContent["Content"]
    Modal --> |"renders"| ModalFooter["Footer + Actions"]
    
    showModal --> |"creates"| ModalContainer["Modal Container"]
    showConfirm --> |"uses"| showModal
    showPrompt --> |"uses"| showModal
```

Sources:
- [app/components/ui-lib.tsx:137-202]()
- [app/components/ui-lib.tsx:204-223]()
- [app/components/ui-lib.tsx:341-390]()
- [app/components/ui-lib.tsx:414-467]()

### Toast Notifications

The toast notification system provides a non-intrusive way to display messages to users.

```mermaid
graph TD
    showToast["showToast Function"] --> |"creates"| ToastContainer["Toast Container"]
    ToastContainer --> |"renders"| Toast["Toast Component"]
    Toast --> |"contains"| Content["Content"]
    Toast --> |"optionally contains"| Action["Action Button"]
```

Sources:
- [app/components/ui-lib.tsx:225-253]()
- [app/components/ui-lib.tsx:255-285]()

## Sidebar Navigation

The sidebar provides navigation and session management capabilities:

```mermaid
graph TD
    subgraph "Sidebar Component"
        SidebarHeader["Sidebar Header"]
        SidebarBody["Sidebar Body"]
        SidebarTail["Sidebar Tail"]
        SidebarDrag["Sidebar Drag Handle"]
    end
    
    SidebarHeader --> Title["Title & Logo"]
    SidebarHeader --> ActionButtons["Template & Settings Buttons"]
    
    SidebarBody --> ChatList["ChatList Component"]
    
    SidebarTail --> Actions["Action Buttons"]
    SidebarTail --> NewChat["New Chat Button"]
    
    Actions --> ThemeToggle["Theme Toggle"]
    Actions --> GithubLink["Github Link"]
    Actions --> WebsiteLink["Website Link"]
```

Sources:
- [app/components/sidebar.tsx:134-270]()
- [app/components/home.module.scss:40-75]()
- [app/components/chat-list.tsx:106-175]()

The sidebar includes:
1. Header with application title and logo
2. Action buttons for Templates and Settings
3. ChatList component showing all available chat sessions
4. Actions including theme toggle and external links
5. New Chat button for creating sessions
6. Drag handle for resizing the sidebar

## State Management Integration

The application uses Zustand stores for state management, with several stores handling different aspects of the application state:

```mermaid
graph TD
    subgraph "Zustand Stores"
        ChatStore["useChatStore<br>(Chat Sessions & Messages)"]
        ConfigStore["useAppConfig<br>(App & Model Configuration)"]
        PromptStore["usePromptStore<br>(Prompt Templates)"]
        TemplateStore["useTemplateStore<br>(Chat Templates)"]
    end
    
    subgraph "Components Using Stores"
        Chat["Chat Component"]
        Settings["Settings Component"]
        SideBar["SideBar Component"]
        Home["Home Component"]
    end
    
    ChatStore --> Chat
    ChatStore --> SideBar
    
    ConfigStore --> Chat
    ConfigStore --> Settings
    ConfigStore --> Home
    
    PromptStore --> Chat
    PromptStore --> Settings
    
    TemplateStore --> Chat
```

Sources:
- [app/components/chat.tsx:35-45]()
- [app/components/home.tsx:27-30]()
- [app/components/settings.tsx:16-22]()

For more details on the state management architecture, see [State Management](#2.2).

## Summary

The core components of WebLLM Chat form a modular and flexible architecture that enables:

1. In-browser inference using WebGPU through WebLLM
2. Remote inference through the MLCLLM API
3. A responsive and intuitive user interface
4. Efficient state management using Zustand stores
5. Multiple UI views for different aspects of the application

These components work together to create a privacy-focused chat application that can run large language models directly in the browser, providing a seamless experience without sending user data to external servers when using the WebLLM client.

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/client/api.ts](app/client/api.ts)
- [app/client/webllm.ts](app/client/webllm.ts)
- [app/components/model-config.tsx](app/components/model-config.tsx)
- [app/constant.ts](app/constant.ts)
- [app/store/chat.ts](app/store/chat.ts)
- [app/store/config.ts](app/store/config.ts)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



## Purpose and Scope

This document describes the state management system used in WebLLM Chat. The application uses Zustand to manage and persist application state, including configuration settings, chat sessions, templates, and prompts. For information about the specific UI components that use this state, see [User Interface](#4).

## Overview

WebLLM Chat employs a state management architecture based on Zustand, a lightweight state management library that provides a simple hook-based API. The application uses multiple specialized stores, each responsible for a different domain of state, with persistence to localStorage for session continuity.

```mermaid
graph TD
    subgraph "Zustand Stores"
        useChatStore["useChatStore<br>(Chat Sessions & Messages)"]
        useAppConfig["useAppConfig<br>(App & Model Configuration)"]
        usePromptStore["usePromptStore<br>(Prompt Templates)"]
        useTemplateStore["useTemplateStore<br>(Chat Templates)"]
        
        useAppConfig -- "provides model settings" --> useChatStore
        useTemplateStore -- "provides chat contexts" --> useChatStore
    end
    
    subgraph "UI Components"
        ChatUI["ChatBody & InputPanel"]
        SettingsUI["Settings Components"]
        TemplateUI["Template Components"]
    end
    
    subgraph "LLM Integration"
        WebLLMClient["WebLLMApi"]
        MLCLLMClient["MLCLLMApi"]
    end
    
    ChatUI -- "reads/updates" --> useChatStore
    SettingsUI -- "reads/updates" --> useAppConfig
    TemplateUI -- "reads/updates" --> useTemplateStore
    ChatUI -- "reads" --> usePromptStore
    
    useChatStore -- "sends requests" --> WebLLMClient
    useChatStore -- "sends requests" --> MLCLLMClient
    useAppConfig -- "configures" --> WebLLMClient
    useAppConfig -- "configures" --> MLCLLMClient
```

Sources:
- [app/store/config.ts]()
- [app/store/chat.ts]()
- [app/client/webllm.ts]()

## Store Creation Mechanism

All stores in WebLLM Chat are created using a custom `createPersistStore` utility function that extends Zustand with persistence functionality. This utility enables:

1. State persistence to localStorage using a specified key
2. Version-based migration for handling schema changes
3. Typesafe state updates using setters

```mermaid
flowchart TD
    A["createPersistStore(initialState, methods, options)"] --> B["Create Zustand Store"]
    B --> C["Add persistence to localStorage"]
    C --> D["Add version migration"]
    D --> E["Return Store Hook"]
```

The stores are persisted using keys defined in the `StoreKey` enum:

| Store           | Storage Key           | Purpose                      |
|-----------------|------------------------|------------------------------|
| useAppConfig    | app-config            | Application configuration    |
| useChatStore    | chat-next-web-store   | Chat sessions and messages   |
| useTemplateStore| templates-store       | Chat context templates       |
| usePromptStore  | prompt-store          | Prompt suggestions           |

Sources:
- [app/constant.ts:32-40]()
- [app/store/config.ts:219-220]()
- [app/store/chat.ts:684-685]()
- [app/utils/store.ts]()

## Configuration Store (useAppConfig)

The configuration store handles all application-wide settings, including UI preferences and model configuration.

### State Structure

```mermaid
classDiagram
    class ConfigType {
        +lastUpdate: number
        +submitKey: SubmitKey
        +fontSize: number
        +theme: Theme
        +sidebarWidth: number
        +historyMessageCount: number
        +modelClientType: ModelClient
        +models: ModelRecord[]
        +cacheType: CacheType
        +modelConfig: ModelConfig
    }
    
    class ModelConfig {
        +model: Model
        +temperature: number
        +context_window_size?: number
        +top_p: number
        +max_tokens: number
        +presence_penalty: number
        +frequency_penalty: number
        +mlc_endpoint: string
    }
    
    ConfigType "1" -- "1" ModelConfig: contains
```

### Store Methods

The configuration store provides these main methods:

- `reset()`: Resets all configuration to default values
- `selectModel(model: Model)`: Updates the current model and its recommended settings
- `setModels(models: ModelRecord[])`: Updates the list of available models
- `updateModelConfig(config: Partial<ModelConfig>)`: Updates specific model configuration parameters

Sources:
- [app/store/config.ts:52-79]() - ConfigType definition
- [app/store/config.ts:37-50]() - ModelConfig definition
- [app/store/config.ts:170-217]() - Store methods

## Chat Store (useChatStore)

The chat store manages chat sessions, messages, and their generation state. It's the core store for the application's main functionality.

### State Structure

```mermaid
classDiagram
    class ChatState {
        +sessions: ChatSession[]
        +currentSessionIndex: number
    }
    
    class ChatSession {
        +id: string
        +topic: string
        +memoryPrompt: string
        +messages: ChatMessage[]
        +stat: ChatStat
        +lastUpdate: number
        +lastSummarizeIndex: number
        +clearContextIndex?: number
        +isGenerating: boolean
        +template: Template
    }
    
    class ChatMessage {
        +id: string
        +date: string
        +role: "user" | "assistant" | "system"
        +content: string | MultimodalContent[]
        +streaming?: boolean
        +isError?: boolean
        +stopReason?: ChatCompletionFinishReason
        +model?: Model
        +usage?: CompletionUsage
    }
    
    ChatState "1" -- "*" ChatSession: contains
    ChatSession "1" -- "*" ChatMessage: contains
```

### Message Flow

The chat store orchestrates the flow of messages between the user interface and the LLM client:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Chat UI Component"
    participant ChatStore as "useChatStore"
    participant AppConfig as "useAppConfig"
    participant LLMClient as "LLM Client (WebLLM/MLCLLM)"
    
    User->>UI: Enter message
    UI->>ChatStore: onUserInput(content, llm, images?)
    ChatStore->>AppConfig: Get model config
    ChatStore->>ChatStore: Create user message
    ChatStore->>ChatStore: Create initial bot message
    ChatStore->>ChatStore: getMessagesWithMemory()
    Note right of ChatStore: Combines system prompts, memory, and recent messages
    ChatStore->>LLMClient: chat(messages, config)
    
    loop Streaming Response
        LLMClient-->>ChatStore: onUpdate(partialMessage)
        ChatStore-->>UI: Update UI with streaming content
    end
    
    LLMClient-->>ChatStore: onFinish(finalMessage, stopReason, usage)
    ChatStore->>ChatStore: Update message stats
    ChatStore->>ChatStore: Summarize if needed
    ChatStore-->>UI: Update UI with completed message
```

### Key Methods

The chat store provides a comprehensive set of methods:

| Method | Purpose |
|--------|---------|
| `clearSessions()` | Removes all sessions and creates a new empty one |
| `selectSession(index)` | Changes the current active session |
| `newSession(template?)` | Creates a new chat session with optional template |
| `deleteSession(index)` | Removes a session with option to revert |
| `currentSession()` | Returns the active session |
| `onUserInput(content, llm, images?)` | Processes user input and triggers LLM generation |
| `getMessagesWithMemory()` | Gets relevant messages for context window |
| `summarizeSession(llm)` | Creates memory summary for long chats |
| `stopStreaming()` | Stops message generation in progress |

Sources:
- [app/store/chat.ts:21-29]() - ChatMessage type
- [app/store/chat.ts:48-61]() - ChatSession interface
- [app/store/chat.ts:130-133]() - Default chat state
- [app/store/chat.ts:135-681]() - Chat store implementation
- [app/store/chat.ts:283-387]() - onUserInput method

## State Persistence

Both stores implement persistence with versioning to handle schema changes over time:

```typescript
// Configuration store persistence
{
  name: StoreKey.Config,
  version: 0.62,
  migrate: (persistedState, version) => {
    if (version < 0.62) {
      return {
        ...DEFAULT_CONFIG,
        ...(persistedState as any),
        models: DEFAULT_MODELS as any as ModelRecord[],
      };
    }
    return persistedState;
  },
}

// Chat store persistence
{
  name: StoreKey.Chat,
  version: 0.1,
  migrate(persistedState, version): any {
    if (version < 0.1) {
      const store = persistedState as typeof DEFAULT_CHAT_STATE;
      store.sessions.forEach((s) => {
        s.messages.forEach((m) => {
          m.stopReason = "stop";
        });
      });
      return store;
    }
    return persistedState;
  },
}
```

This approach ensures backward compatibility when the application is updated with changes to the state structure.

Sources:
- [app/store/config.ts:218-231]()
- [app/store/chat.ts:683-697]()

## Integration with UI Components

UI components interact with the stores using Zustand's hook-based API:

```mermaid
sequenceDiagram
    participant Component as "React Component"
    participant Store as "Zustand Store"
    
    Component->>Store: Access state via store hook
    Component->>Component: Render UI based on state
    
    User->>Component: Interact with UI
    Component->>Store: Call state update method
    Store->>Store: Update state
    Store-->>Component: State changes trigger re-render
    Component->>Component: Re-render with new state
```

For example, the `ModelConfigList` component accesses the configuration store to display model settings and calls methods to update those settings when the user interacts with the UI.

Sources:
- [app/components/model-config.tsx:20-322]()

## Integration with LLM Clients

The LLM clients use configuration from the `useAppConfig` store and interact with the chat store during message generation:

```mermaid
sequenceDiagram
    participant ChatStore as "useChatStore"
    participant AppConfig as "useAppConfig"
    participant LLMClient as "WebLLMApi/MLCLLMApi"
    
    ChatStore->>AppConfig: Get model configuration
    ChatStore->>LLMClient: chat(messages, config)
    
    LLMClient->>LLMClient: Initialize model if needed
    
    loop During Generation
        LLMClient-->>ChatStore: Report progress via onUpdate callback
        ChatStore->>ChatStore: Update message content
    end
    
    LLMClient-->>ChatStore: Complete via onFinish callback
    ChatStore->>ChatStore: Update message metadata (usage, stopReason)
```

The `WebLLMApi` class uses the configuration to initialize and configure the WebLLM engine, and it reports generation progress back to the chat store via callbacks.

Sources:
- [app/client/webllm.ts:36-224]()
- [app/client/api.ts:72-76]() - LLMApi abstract class
- [app/store/chat.ts:344-387]() - Chat LLM interaction

## Summary

The state management system in WebLLM Chat provides:

1. Centralized state management using Zustand stores
2. Persistence across sessions using localStorage
3. Type-safe state updates and access
4. Clean separation of concerns between different types of state
5. Efficient integration with UI components and LLM clients

This architecture enables the application to maintain complex state while providing a responsive and persistent user experience.

Sources:
- [app/store/config.ts]()
- [app/store/chat.ts]()
- [app/constant.ts]()
- [app/client/api.ts]()
- [app/client/webllm.ts]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/model-config.tsx](app/components/model-config.tsx)
- [app/config/build.ts](app/config/build.ts)
- [app/config/client.ts](app/config/client.ts)
- [app/constant.ts](app/constant.ts)
- [app/layout.tsx](app/layout.tsx)
- [app/store/config.ts](app/store/config.ts)
- [next.config.mjs](next.config.mjs)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



The Configuration System in WebLLM Chat manages application settings, model parameters, and user preferences. This system enables users to customize their experience while providing sensible defaults for quick startup. This page documents the architecture, components, and usage of the configuration system.

## Architecture Overview

The configuration system is built around a central store using Zustand with persistence capabilities. Configuration data is stored in the browser's localStorage, allowing settings to persist between sessions.

```mermaid
flowchart TB
    subgraph "Configuration System"
        config["useAppConfig Store"]
        default["DEFAULT_CONFIG"]
        validators["ModalConfigValidator"]
        model_defaults["DEFAULT_MODEL_CONFIG"]
        store_mechanism["createPersistStore"]
    end

    subgraph "Storage"
        localStorage["localStorage\n(StoreKey.Config)"]
    end

    subgraph "Components"
        settings["Settings UI"]
        model_config["ModelConfigList"]
    end

    default --> config
    model_defaults --> config
    config <--> store_mechanism
    store_mechanism <--> localStorage
    validators --> model_config
    config <--> settings
    config <--> model_config
```

Sources: [app/store/config.ts:170-232](), [app/constant.ts:32-40]()

The configuration system is initialized with default values and can be updated through UI components. Changes are automatically persisted to localStorage using the key defined in `StoreKey.Config`.

## Configuration Data Structure

The core configuration is defined by the `ConfigType` interface, which contains all configurable aspects of the application.

```mermaid
classDiagram
    class ConfigType {
        lastUpdate: number
        submitKey: SubmitKey
        avatar: string
        fontSize: number
        theme: Theme
        tightBorder: boolean
        sendPreviewBubble: boolean
        enableAutoGenerateTitle: boolean
        sidebarWidth: number
        disablePromptHint: boolean
        hideBuiltinTemplates: boolean
        sendMemory: boolean
        historyMessageCount: number
        compressMessageLengthThreshold: number
        enableInjectSystemPrompts: boolean
        template: string
        modelClientType: ModelClient
        models: ModelRecord[]
        cacheType: CacheType
        logLevel: LogLevel
        modelConfig: ModelConfig
    }

    class ModelConfig {
        model: Model
        temperature: number
        context_window_size?: number
        top_p: number
        max_tokens: number
        presence_penalty: number
        frequency_penalty: number
        mlc_endpoint: string
    }

    ConfigType --> ModelConfig: contains
```

Sources: [app/store/config.ts:37-50](), [app/store/config.ts:52-79]()

## Default Configuration Values

The system provides default configuration values to ensure the application works correctly without user configuration. These defaults include:

| Configuration Category | Default Values |
|------------------------|----------------|
| UI Settings | Theme: Auto, Font Size: 14px, Sidebar Width: 320px |
| Input Settings | Submit Key: Enter, Send Preview Bubble: true |
| Model Settings | Model: Llama-3.2-1B-Instruct-q4f32_1-MLC, Temperature: 1.0, Top P: 1 |
| Memory Settings | History Message Count: 4, Compress Message Threshold: 1000 |
| Client Type | WebLLM (in-browser inference) |

Sources: [app/store/config.ts:83-100](), [app/store/config.ts:102-129]()

## Configuration Store API

The configuration store (`useAppConfig`) provides methods to interact with the configuration:

```mermaid
flowchart LR
    subgraph "useAppConfig Store API"
        direction TB
        reset["reset()"]
        selectModel["selectModel(model: Model)"]
        setModels["setModels(models: ModelRecord[])"]
        updateModelConfig["updateModelConfig(config: Partial<ModelConfig>)"]
    end

    UI["User Interface"] --> reset
    UI --> selectModel
    UI --> setModels
    UI --> updateModelConfig

    reset --> Store["Configuration Store"]
    selectModel --> Store
    setModels --> Store
    updateModelConfig --> Store
    
    Store --> localStorage["localStorage (persistence)"]
```

Sources: [app/store/config.ts:170-217]()

The store is created using the custom `createPersistStore` utility, which handles automatic persistence to localStorage.

## Model Configuration

The model configuration is a central part of the overall configuration system. It controls which LLM is used and how it behaves during inference.

### Model Client Types

WebLLM Chat supports two modes of operation:

```mermaid
flowchart TB
    subgraph "Model Client Types"
        WEBLLM["WebLLM\n(In-Browser Inference)"]
        MLCLLM_API["MLC-LLM API\n(Remote Inference)"]
    end

    WEBLLM --> WebGPU["WebGPU API"]
    MLCLLM_API --> APIEndpoint["Custom API Endpoint"]

    WebGPU --> LocalProcessing["Local Model Processing"]
    APIEndpoint --> RemoteProcessing["Remote Model Processing"]
```

Sources: [app/store/config.ts:32-35](), [app/components/model-config.tsx:52-58]()

### Model Parameters

The model configuration includes several parameters that affect generation behavior:

| Parameter | Description | Valid Range | Default |
|-----------|-------------|------------|---------|
| Temperature | Controls randomness of outputs | 0.0 - 2.0 | 1.0 |
| Top P | Controls token sampling probability threshold | 0.0 - 1.0 | 1.0 |
| Max Tokens | Maximum number of tokens to generate | 1024 - 512000 | 4000 |
| Presence Penalty | Reduces repetition by penalizing already-used tokens | -2.0 - 2.0 | 0.0 |
| Frequency Penalty | Reduces repetition by penalizing frequently used tokens | -2.0 - 2.0 | 0.0 |
| Context Window Size | Maximum context window length | 1K - 128K | Varies by model |

Sources: [app/components/model-config.tsx:114-211](), [app/store/config.ts:37-50]()

## Model Selection System

WebLLM Chat provides a comprehensive model selection system with numerous pre-configured models organized by family.

```mermaid
flowchart TB
    subgraph "Model Selection"
        ModelSelect["ModelSelect Component"] 
        ModelConfig["ModelConfig Component"]
        ModelStore["Model Configuration in Store"]
    end

    subgraph "Model Families"
        LLAMA["LLAMA Models"]
        PHI["PHI Models"]
        MISTRAL["MISTRAL Models"]
        GEMMA["GEMMA Models"]
        QWEN["QWEN Models"]
        OTHERS["Other Model Families"]
    end

    ModelSelect --> ModelStore
    ModelConfig --> ModelStore
    
    ModelStore --> LLAMA
    ModelStore --> PHI
    ModelStore --> MISTRAL
    ModelStore --> GEMMA
    ModelStore --> QWEN
    ModelStore --> OTHERS
```

Sources: [app/constant.ts:69-80](), [app/components/model-config.tsx:249-258]()

Each model comes with recommended configuration values for optimal performance, which are automatically applied when a model is selected.

## Configuration Validation

The system includes validation for model configuration parameters to ensure values are within acceptable ranges.

```mermaid
flowchart LR
    subgraph "Model Configuration Validators"
        model["model(x: string)"]
        max_tokens["max_tokens(x: number)"]
        context_window_size["context_window_size(x: number)"]
        presence_penalty["presence_penalty(x: number)"]
        frequency_penalty["frequency_penalty(x: number)"]
        temperature["temperature(x: number)"]
        top_p["top_p(x: number)"]
    end

    UserInput["User Input"] --> Validators["ModalConfigValidator"]
    Validators --> model
    Validators --> max_tokens
    Validators --> context_window_size
    Validators --> presence_penalty
    Validators --> frequency_penalty
    Validators --> temperature
    Validators --> top_p
    
    model --> ValidatedConfig["Validated Configuration"]
    max_tokens --> ValidatedConfig
    context_window_size --> ValidatedConfig
    presence_penalty --> ValidatedConfig
    frequency_penalty --> ValidatedConfig
    temperature --> ValidatedConfig
    top_p --> ValidatedConfig
```

Sources: [app/store/config.ts:146-168](), [app/store/config.ts:133-144]()

The `limitNumber` function ensures numeric parameters stay within their specified ranges, returning a default value if the input is invalid.

## UI Components for Configuration

The primary UI component for model configuration is `ModelConfigList`, which renders different options based on the selected model client type.

```mermaid
flowchart TB
    subgraph "ModelConfigList Component"
        clientType["Model Client Type Selector"]
        webLLMConfig["WebLLM Configuration Options"]
        mlcLLMConfig["MLC-LLM API Configuration Options"]
        modelSelector["Model Selector"]
        parameterControls["Parameter Input Controls"]
    end

    clientType --> choiceLogic["Client Type Decision"]
    choiceLogic -- "If WebLLM" --> webLLMConfig
    choiceLogic -- "If MLC-LLM API" --> mlcLLMConfig
    
    webLLMConfig --> modelSelector
    webLLMConfig --> parameterControls
    
    mlcLLMConfig --> apiEndpoint["API Endpoint Configuration"]
    mlcLLMConfig --> modelSelector

    modelSelector --> ModelSelectModal["Model Selection Modal"]
    apiEndpoint --> APIConnectModal["API Connection Modal"]
```

Sources: [app/components/model-config.tsx:20-322]()

## Configuration Persistence and Migration

The configuration system supports version-based migration to ensure compatibility when the application structure changes.

```mermaid
flowchart LR
    OldConfig["Old Configuration\n(version < 0.62)"] --> MigrationFunc["migrate() Function"]
    MigrationFunc --> NewConfig["New Configuration\n(version >= 0.62)"]
    
    MigrationFunc -- "If older version" --> ApplyDefaults["Apply Default Models"]
    MigrationFunc -- "If current version" --> ReturnAsIs["Return Unchanged"]
    
    ApplyDefaults --> NewConfig
    ReturnAsIs --> NewConfig
```

Sources: [app/store/config.ts:218-231]()

The migration function ensures that configuration data from previous versions is properly updated to match the current application structure. For example, when upgrading from a version before 0.62, the system will apply the default models list while preserving other user settings.

## Integration with Other Systems

The configuration system integrates with other parts of the application, particularly the chat system and model loading mechanism.

```mermaid
flowchart TB
    subgraph "Configuration System"
        appConfig["useAppConfig Store"]
        modelConfig["Model Configuration"]
    end
    
    subgraph "Chat System"
        chatStore["useChatStore"]
        chatMessages["Chat Messages"]
    end
    
    subgraph "Model System"
        webLLMClient["WebLLM Client"]
        mlcLLMClient["MLC-LLM API Client"]
        modelLoader["Model Loading Process"]
    end
    
    appConfig --> modelConfig
    modelConfig --> ClientSelection["Client Type Selection"]
    
    ClientSelection -- "If WebLLM" --> webLLMClient
    ClientSelection -- "If MLC-LLM API" --> mlcLLMClient
    
    modelConfig --> modelLoader
    modelConfig --> chatStore
    
    webLLMClient --> chatMessages
    mlcLLMClient --> chatMessages
```

The configuration system serves as the central repository for user preferences and model settings, affecting how the chat system operates and how models are loaded and used.

## Conclusion

The WebLLM Chat configuration system provides a flexible, user-friendly way to customize the application experience. It handles everything from UI preferences to detailed model parameters, with appropriate defaults and validation to ensure the application works correctly. The Zustand-based persistent store ensures that user preferences are saved between sessions, providing a seamless experience.

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/chat-list.tsx](app/components/chat-list.tsx)
- [app/components/home.module.scss](app/components/home.module.scss)
- [app/components/home.tsx](app/components/home.tsx)
- [app/components/settings.tsx](app/components/settings.tsx)
- [app/components/sidebar.tsx](app/components/sidebar.tsx)
- [app/components/ui-lib.module.scss](app/components/ui-lib.module.scss)
- [app/components/ui-lib.tsx](app/components/ui-lib.tsx)
- [app/styles/globals.scss](app/styles/globals.scss)

</details>



This document provides a comprehensive overview of the WebLLM Chat user interface system, explaining its structure, components, theming, and responsive design. It focuses on the frontend presentation layer that users interact with, while the underlying state management and data flow are covered in [State Management](#2.2).

## 1. UI Architecture Overview

The WebLLM Chat application is built with a responsive, component-based UI architecture designed to provide a clean chat experience while maintaining flexibility across different screen sizes and devices.

### Component Structure Diagram

```mermaid
graph TD
    subgraph "Root Component"
        App["App"] --> Home["Home"]
        Home --> Router["Router"]
        Router --> Screen["Screen"]
    end

    subgraph "Main Layout"
        Screen --> SideBar["SideBar"]
        Screen --> WindowContent["WindowContent"]
    end
    
    subgraph "Content Routes"
        WindowContent --> ChatRoute["Chat Route"]
        WindowContent --> SettingsRoute["Settings Route"]
        WindowContent --> TemplatesRoute["Templates Route"]
    end

    subgraph "Sidebar Components"
        SideBar --> SidebarHeader["SidebarHeader"]
        SideBar --> ChatList["ChatList"]
        SideBar --> SidebarActions["SidebarActions"]
    end

    subgraph "UI Library"
        UILib["UI-Lib"] --> Modal["Modal"]
        UILib --> List["List"]
        UILib --> ListItem["ListItem"]
        UILib --> Input["Input"]
        UILib --> Toast["Toast"]
        UILib --> Selector["Selector"]
    end
    
    WindowContent -- "renders based on route" --> UILib
```

Sources:
- [app/components/home.tsx:6-46]()
- [app/components/home.tsx:128-162]()
- [app/components/ui-lib.tsx:19-180]()

The UI architecture follows a hierarchical structure where the App component initializes the core application, and the Home component sets up routing and global contexts. The Screen component then divides the interface into the SideBar and WindowContent areas, with different content rendered based on the current route.

## 2. Layout System

The application uses a flexible layout system with a resizable sidebar and main content area, managed through CSS variables and React components.

### Layout Structure Diagram

```mermaid
graph TD
    subgraph "Screen Component"
        Container["Container div"] --> SideBar["Sidebar"]
        Container --> WindowContent["Window Content"]
    end
    
    subgraph "CSS Variables"
        Variables["Layout Variables"] --> SidebarWidth["--sidebar-width"]
        Variables --> WindowWidth["--window-width"]
        Variables --> WindowHeight["--window-height"]
        Variables --> ContentWidth["--window-content-width"]
    end
    
    SidebarWidth --> SideBar
    ContentWidth --> WindowContent

    subgraph "Responsive Behavior"
        ResponsiveLogic["Media Queries"] --> MobileLayout["Mobile Layout"]
        ResponsiveLogic --> DesktopLayout["Desktop Layout"]
        DragBehavior["Sidebar Drag"] -- "updates" --> SidebarWidth
    end
```

Sources:
- [app/components/home.module.scss:1-42]()
- [app/components/home.tsx:128-162]()
- [app/styles/globals.scss:66-89]()

The layout is dynamically adjusted using CSS variables defined at the root level and modified based on user interactions and screen size. The main container has customizable width and height, while the sidebar width can be adjusted through dragging.

Key layout features:
- Resizable sidebar with drag functionality
- Responsive design for mobile and desktop screens
- CSS variables for dynamic layout control
- Collapsible sidebar in narrow mode

### CSS Variables System 

The application uses a comprehensive set of CSS variables to manage layout dimensions and styling properties:

```
--window-width: 90vw
--window-height: 90vh
--sidebar-width: 300px (default)
--window-content-width: calc(100% - var(--sidebar-width))
```

These variables are dynamically updated based on user interactions and screen size changes.

Sources:
- [app/styles/globals.scss:66-89]()
- [app/components/sidebar.tsx:60-126]()

## 3. Core UI Components

The application includes a reusable set of UI components that form the building blocks of the interface.

### 3.1 Base Components

```mermaid
graph TD
    subgraph "UI Library Components"
        Modal["Modal"] -- "composed of" --> ModalHeader["Modal Header"]
        Modal -- "composed of" --> ModalContent["Modal Content"]
        Modal -- "composed of" --> ModalFooter["Modal Footer"]
        
        List["List"] -- "contains" --> ListItem["ListItem"]
        
        Input["Input"] -- "variants" --> TextInput["Text Input"]
        Input -- "variants" --> PasswordInput["Password Input"]
        
        Toast["Toast"]
        
        Selector["Selector"]
    end
    
    subgraph "Usage"
        Settings["Settings Screen"] -- "uses" --> Modal
        Settings -- "uses" --> List
        Chat["Chat Screen"] -- "uses" --> Input
        App["Application"] -- "uses" --> Toast
    end
```

Sources:
- [app/components/ui-lib.tsx:19-542]()
- [app/components/ui-lib.module.scss:1-381]()

The UI library provides several core components:

1. **Modal**: Dialog windows for actions requiring user attention
2. **List/ListItem**: Structured list displays for settings and options
3. **Input**: Text input components with various styles and behaviors
4. **Toast**: Temporary notifications
5. **Selector**: Selection menus for choosing from multiple options

These components follow consistent styling patterns and are used throughout the application to maintain a cohesive user experience.

### 3.2 SideBar Component

The sidebar provides navigation and session management capabilities:

```mermaid
graph TD
    subgraph "SideBar Structure"
        SideBar["SideBar"] --> SidebarHeader["Sidebar Header"]
        SideBar --> SidebarBody["Sidebar Body"]
        SideBar --> SidebarTail["Sidebar Tail"]
        SideBar --> SidebarDrag["Sidebar Drag Handle"]
        
        SidebarHeader --> Logo["MLC Logo"]
        SidebarHeader --> Title["App Title"]
        SidebarHeader --> Subtitle["App Subtitle"]
        
        SidebarBody --> ChatList["Chat List"]
        
        SidebarTail --> Actions["Action Buttons"]
        SidebarTail --> NewChat["New Chat Button"]
        
        ChatList --> ChatItems["Chat Items"]
    end
    
    subgraph "Interactions"
        SidebarDrag -- "drag to resize" --> SideBar
        NewChat -- "creates new session" --> ChatStore["Chat Store"]
        Actions -- "theme toggle" --> ThemeSystem["Theme System"]
        ChatItems -- "select session" --> ChatStore
    end
```

Sources:
- [app/components/sidebar.tsx:134-270]()
- [app/components/home.module.scss:40-336]()
- [app/components/chat-list.tsx:23-175]()

The sidebar includes:
- Logo and application title
- List of chat sessions with drag-and-drop reordering
- Action buttons for theme switching and external links
- New chat button
- Resize handle for adjusting sidebar width

It adapts between a full-width mode and a narrow icon-only mode based on user preference or screen size.

## 4. Theming System

The application implements a flexible theming system with light, dark, and auto modes.

### Theme Management Diagram

```mermaid
graph TD
    subgraph "Theme System"
        ThemeConfig["Theme Config"] -- "stores current theme" --> ThemeState["Theme State"]
        ThemeState -- "applies" --> DocClasses["Document Body Classes"]
        ThemeState -- "updates" --> MetaTags["Meta Theme Color Tags"]
        
        UserAction["User Theme Toggle"] -- "updates" --> ThemeConfig
        SystemPreference["System Color Scheme"] -- "influences" --> AutoTheme["Auto Theme Mode"]
    end
    
    subgraph "CSS Implementation"
        LightTheme["Light Theme Variables"]
        DarkTheme["Dark Theme Variables"]
        CSSRoot["Root Variables"]
        
        DocClasses -- "selects" --> LightTheme
        DocClasses -- "selects" --> DarkTheme
        MediaQuery["@media prefers-color-scheme"] -- "influences" --> CSSRoot
    end
```

Sources:
- [app/components/home.tsx:69-98]()
- [app/styles/globals.scss:4-60]()
- [app/components/sidebar.tsx:148-155]()

The theming system works by:
1. Storing theme preference (light/dark/auto) in the application config
2. Applying appropriate CSS classes to the document body
3. Using CSS variables to define theme-specific colors and styles
4. Supporting system preference detection through media queries
5. Providing a user toggle in the sidebar for manual theme switching

### Theme CSS Variables

The application defines comprehensive sets of CSS variables for both light and dark themes:

| Category | Light Theme | Dark Theme |
|----------|-------------|------------|
| Background | `--white: white` | `--white: rgb(30, 30, 30)` |
| Text | `--black: rgb(48, 48, 48)` | `--black: rgb(187, 187, 187)` |
| Primary | `--primary: rgb(90, 96, 135)` | `--primary: rgb(60, 72, 144)` |
| Secondary | `--second: rgb(228, 229, 241)` | `--second: rgb(36, 40, 52)` |
| Borders | `--border-in-light: 1px solid rgb(222, 222, 222)` | `--border-in-light: 1px solid rgba(255, 255, 255, 0.192)` |

Sources:
- [app/styles/globals.scss:4-51]()

## 5. Main UI Screens

The application features several key screens accessed through the router.

### 5.1 Screen Routing Diagram

```mermaid
graph TD
    subgraph "Route System"
        Router["React Router"] --> Routes["Routes Component"]
        Routes --> HomeRoute["Path.Home Route"]
        Routes --> ChatRoute["Path.Chat Route"]
        Routes --> SettingsRoute["Path.Settings Route"]
        Routes --> TemplatesRoute["Path.Templates Route"]
        
        HomeRoute -- "renders" --> ChatComponent["Chat Component"]
        ChatRoute -- "renders" --> ChatComponent
        SettingsRoute -- "renders" --> SettingsComponent["Settings Component"]
        TemplatesRoute -- "renders" --> TemplateComponent["Template Component"]
    end
    
    subgraph "Navigation"
        SidebarNav["Sidebar Navigation"] -- "navigates to" --> HomeRoute
        SidebarNav -- "navigates to" --> SettingsRoute
        SidebarNav -- "navigates to" --> TemplatesRoute
    end
```

Sources:
- [app/components/home.tsx:151-158]()
- [app/components/sidebar.tsx:183-194]()

### 5.2 Settings Screen

The Settings screen provides configuration options for the application:

```mermaid
graph TD
    subgraph "Settings Screen"
        Settings["Settings Component"] --> Header["Window Header"]
        Settings --> SettingsContent["Settings Content"]
        
        SettingsContent --> ModelConfig["Model Configuration"]
        SettingsContent --> SystemPrompts["System Prompts Settings"]
        SettingsContent --> UISettings["UI Settings"]
        SettingsContent --> TemplateSettings["Template Settings"]
        SettingsContent --> PromptSettings["Prompt Settings"]
        SettingsContent --> DangerZone["Dangerous Actions"]
        
        UISettings --> ThemeSelector["Theme Selector"]
        UISettings --> LangSelector["Language Selector"]
        UISettings --> FontSize["Font Size Control"]
        
        DangerZone --> ResetConfig["Reset Config"]
        DangerZone --> ClearData["Clear Chat Data"]
    end
```

Sources:
- [app/components/settings.tsx:232-571]()

The Settings screen is organized into categorized lists of options, including:
- Model configuration (temperature, top-p, etc.)
- System prompt settings
- UI preferences (theme, language, font size)
- Template and prompt management
- Dangerous actions (reset, clear data)

### 5.3 Mobile Responsiveness

The application implements responsive design for different screen sizes:

```mermaid
graph TD
    subgraph "Responsive Design System"
        MediaQueries["Media Queries"] --> ScreenSizes["Screen Size Detection"]
        ScreenSizes -- "small screens" --> MobileLayout["Mobile Layout"]
        ScreenSizes -- "large screens" --> DesktopLayout["Desktop Layout"]
        
        MobileLayout --> FullWidthContainer["Full Width Container"]
        MobileLayout --> OverlaySidebar["Overlay Sidebar"]
        MobileLayout --> AdaptedComponents["Adapted UI Components"]
        
        useMobileScreen["useMobileScreen Hook"] -- "detects" --> ScreenSizes
        ScreenSizes -- "influences" --> SidebarBehavior["Sidebar Behavior"]
    end
```

Sources:
- [app/styles/globals.scss:77-89]()
- [app/components/home.module.scss:108-134]()

Key responsive features include:
- Media queries for detecting screen size
- Different layouts for mobile and desktop screens
- Slidable overlay sidebar on mobile
- Adjustments to component sizing and spacing
- Custom hook `useMobileScreen` for conditional rendering

## 6. UI Integration with State

The UI components are tightly integrated with the application's state management system:

```mermaid
graph TD
    subgraph "UI Components"
        Chat["Chat Component"]
        Settings["Settings Component"]
        Sidebar["Sidebar Component"]
    end
    
    subgraph "State Stores"
        ChatStore["useChatStore"]
        ConfigStore["useAppConfig"]
        PromptStore["usePromptStore"]
        TemplateStore["useTemplateStore"]
    end
    
    Chat -- "reads/updates" --> ChatStore
    Chat -- "reads" --> ConfigStore
    Chat -- "reads" --> TemplateStore
    
    Settings -- "reads/updates" --> ConfigStore
    Settings -- "reads/updates" --> PromptStore
    
    Sidebar -- "reads/updates" --> ChatStore
    Sidebar -- "reads" --> ConfigStore
    
    ChatStore -- "provides message data" --> Chat
    ConfigStore -- "provides UI settings" --> UI["UI Components"]
    PromptStore -- "provides prompt suggestions" --> Chat
```

Sources:
- [app/components/home.tsx:165-254]()
- [app/components/settings.tsx:232-236]()
- [app/components/sidebar.tsx:135-141]()

The UI components use various state stores to maintain application state:
- `useChatStore`: Manages chat sessions and messages
- `useAppConfig`: Handles application configuration including UI preferences
- `usePromptStore`: Manages available prompts
- `useTemplateStore`: Handles chat templates

UI components subscribe to these stores using hooks, reading state for rendering and dispatching updates based on user interactions.

## 7. UI Component Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant Home as Home Component
    participant Router
    participant Screen
    participant Store as State Stores
    participant UI as UI Components
    
    User->>Home: Access application
    Home->>Store: Initialize stores
    Home->>Home: Apply theme
    Home->>Router: Set up routing
    Router->>Screen: Render screen
    Screen->>UI: Render UI components
    UI->>Store: Subscribe to state
    
    User->>UI: Interact with UI
    UI->>Store: Update state
    Store-->>UI: Notify of state changes
    UI-->>User: Update display
```

Sources:
- [app/components/home.tsx:338-369]()

The UI component lifecycle follows these key steps:
1. The Home component initializes core functionality and state
2. The router directs to the appropriate screen component
3. UI components render based on the current route and state
4. User interactions trigger state updates
5. State changes propagate back to the UI components
6. Components re-render to reflect the updated state

## Summary

The WebLLM Chat user interface is built with a component-based architecture that emphasizes:
- Clean, responsive design that works across devices
- Consistent styling through a shared set of UI components
- Flexible theming with light, dark, and auto modes
- Deep integration with application state
- Clear separation of layout and functionality concerns

The UI layer works in close coordination with the state management system to provide a seamless user experience for interacting with large language models in the browser.

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/chat.module.scss](app/components/chat.module.scss)
- [app/components/chat.tsx](app/components/chat.tsx)
- [app/components/markdown.tsx](app/components/markdown.tsx)
- [app/styles/highlight.scss](app/styles/highlight.scss)
- [app/styles/markdown.scss](app/styles/markdown.scss)

</details>



This page documents the Chat Interface component of the WebLLM Chat application. The Chat Interface is the primary user interaction area where users send messages to and receive responses from large language models running in the browser via WebGPU or through a remote API connection.

For information about the Settings Panel, see [Settings Panel](#4.2). For details about how models are selected and configured, see [Model Selection](#4.3).

## 1. Component Architecture

The Chat Interface consists of several interconnected components organized in a hierarchical structure:

```mermaid
graph TD
    subgraph "Chat Component"
        _Chat["_Chat Component"]
        ChatBody["Chat Body"]
        InputPanel["Chat Input Panel"]
        ChatActions["Chat Actions"]
    end
    
    _Chat --> ChatBody
    _Chat --> InputPanel
    _Chat --> ChatActions
    
    ChatBody --> MessageDisplay["Message Display"]
    MessageDisplay --> UserMessage["User Message"]
    MessageDisplay --> BotMessage["Bot Message"]
    MessageDisplay --> ClearContextDivider["Clear Context Divider"]
    
    UserMessage --> MarkdownContent["Markdown Content"]
    BotMessage --> MarkdownContent
    BotMessage --> MessageActions["Message Actions"]
    
    InputPanel --> TextArea["Text Area"]
    InputPanel --> SendButton["Send Button"]
    InputPanel --> PromptHints["Prompt Hints"]
    InputPanel --> ImageUpload["Image Upload"]
    
    ChatActions --> ClearContext["Clear Context"]
    ChatActions --> EditConversation["Edit Conversation"]
    ChatActions --> QuickPrompt["Quick Prompt"]
    ChatActions --> ModelSelector["Model Selector"]
```

Sources: [app/components/chat.tsx:568-1041](), [app/components/chat.tsx:95-107](), [app/components/chat.tsx:477-558]()

## 2. User Interface Layout

The Chat Interface has a clean, vertically-oriented layout with distinct sections:

```
┌─────────────────────────────────────────────┐
│ Chat Header (Title, Actions)                │
├─────────────────────────────────────────────┤
│                                             │
│ Chat Body (Messages)                        │
│ ┌─────────────────────────────────────────┐ │
│ │ System: Hello! How can I help you...    │ │
│ └─────────────────────────────────────────┘ │
│                                             │
│ ┌─────────────────────────────────────────┐ │
│ │ User: What is WebLLM?                   │ │
│ └─────────────────────────────────────────┘ │
│                                             │
│ ┌─────────────────────────────────────────┐ │
│ │ Assistant: WebLLM is a framework that...│ │
│ │           [Copy] [Delete] [Resend]      │ │
│ └─────────────────────────────────────────┘ │
│                                             │
├─────────────────────────────────────────────┤
│ Input Panel                                 │
│ ┌─────────────────────────────────────────┐ │
│ │ Edit | Prompt | Clear | Model           │ │
│ ├─────────────────────────────────────────┤ │
│ │ [Text input area               ] [Send] │ │
│ │ [Attached Images (if any)]              │ │
│ └─────────────────────────────────────────┘ │
└─────────────────────────────────────────────┘
```

Sources: [app/components/chat.tsx:1042-1214](), [app/components/chat.module.scss:296-348]()

## 3. Data Flow and State Management

The Chat Interface integrates with the application's state management system to handle user interactions and model responses:

```mermaid
sequenceDiagram
    participant User
    participant ChatUI as "Chat UI Components"
    participant ChatStore as "useChatStore"
    participant LLMClient as "LLM Client (WebLLM/MLC-LLM)"
    participant Model as "Language Model"
    
    User->>ChatUI: Enter message & submit
    ChatUI->>ChatStore: onUserInput(content, llm, images?)
    Note right of ChatStore: Creates user message & empty bot message
    ChatStore->>ChatStore: getMessagesWithMemory()
    Note right of ChatStore: Prepares conversation context
    ChatStore->>LLMClient: chat(messages, config)
    LLMClient->>Model: Process request
    
    loop For each token
        Model-->>LLMClient: Stream response token
        LLMClient-->>ChatStore: Update via onUpdate callback
        ChatStore-->>ChatUI: Update UI with partial response
    end
    
    Model-->>LLMClient: Complete response
    LLMClient-->>ChatStore: Call onFinish with final content
    ChatStore->>ChatStore: Update message statistics
    ChatStore-->>ChatUI: Update UI with final message
```

Sources: [app/components/chat.tsx:673-693](), [app/components/chat.tsx:713-716](), [app/components/chat.tsx:749-763]()

## 4. Key Components and Their Functions

### 4.1 Message Display

Messages in the chat interface are rendered with different styles based on their role (user or assistant) and support rich content formatting through the Markdown component.

```mermaid
graph TD
    subgraph "Message Components"
        Message["Chat Message"]
        Header["Message Header"]
        Content["Message Content"]
        Actions["Message Actions"]
    end
    
    Message --> Header
    Message --> Content
    Message --> Actions
    
    Header --> Avatar["Avatar"]
    Header --> RoleName["Role Name"]
    Header --> ModelName["Model Name"]
    
    Content --> MarkdownRenderer["Markdown Renderer"]
    Content --> ImageContent["Image Content"]
    
    MarkdownRenderer --> CodeBlocks["Code Blocks"]
    MarkdownRenderer --> MathEquations["Math Equations"]
    MarkdownRenderer --> MermaidDiagrams["Mermaid Diagrams"]
    
    Actions --> CopyButton["Copy Button"]
    Actions --> DeleteButton["Delete Button"]
    Actions --> ResendButton["Resend Button"]
```

Sources: [app/components/chat.tsx:1146-1279](), [app/components/chat.module.scss:350-438](), [app/components/markdown.tsx:176-205]()

The Markdown component supports:
- Code syntax highlighting
- Math expressions using KaTeX
- Mermaid diagrams
- GitHub-flavored markdown (tables, lists, etc.)

Sources: [app/components/markdown.tsx:139-171](), [app/styles/markdown.scss:93-1126](), [app/styles/highlight.scss:1-115]()

### 4.2 Input Panel

The input panel manages user input and provides various features:

| Feature | Description | Implementation |
|---------|-------------|---------------|
| Text Input | Auto-growing textarea for user messages | `app/components/chat.tsx:620-636` |
| Submit Handling | Processes user input on submission | `app/components/chat.tsx:243-288`, `673-693` |
| Command Detection | Detects and executes chat commands | `app/components/chat.tsx:642-671` |
| Prompt Hints | Shows suggested prompts as user types | `app/components/chat.tsx:292-361`, `571-618` |
| Image Upload | Allows attaching images for vision models | `app/components/chat.tsx:952-1039` |

Sources: [app/components/chat.tsx:548-663](), [app/components/chat.module.scss:548-669]()

### 4.3 Chat Actions

The Chat Actions component provides buttons for various chat operations:

```mermaid
graph LR
    subgraph "ChatActions"
        ImageUpload["Upload Image"]
        EditConversation["Edit Conversation"]
        QuickPrompt["Quick Prompt"]
        ClearContext["Clear Context"]
        ModelSelect["Model Select"]
    end
    
    ImageUpload --> HandleUpload["props.uploadImage()"]
    EditConversation --> ShowPromptSetting["props.showPromptSetting()"]
    QuickPrompt --> ShowPromptHints["props.showPromptHints()"]
    ClearContext --> UpdateSession["chatStore.updateCurrentSession()"]
    ModelSelect --> ShowModelSelector["setShowModelSelector(true)"]
```

Sources: [app/components/chat.tsx:477-558](), [app/components/chat.module.scss:45-115]()

### 4.4 Scroll Management

The chat interface implements intelligent scroll management to handle long conversations:

- Automatic scrolling to bottom for new messages
- Manual scroll controls for navigating through history
- Pagination to efficiently render large conversations

Sources: [app/components/chat.tsx:445-475](), [app/components/chat.tsx:876-917](), [app/components/chat.tsx:95-107]()

## 5. User Interactions and Features

### 5.1 Message Submission

The message submission flow handles various input methods:

1. User enters text in the input area
2. Optional: User attaches images (for vision models)
3. User submits via:
   - Send button click
   - Keyboard shortcut (configurable: Enter, Ctrl+Enter, etc.)
4. Input is processed and sent to the LLM
5. Response is streamed back and displayed in real-time

Sources: [app/components/chat.tsx:673-693](), [app/components/chat.tsx:243-288]()

### 5.2 Message Actions

Each message in the chat supports several actions:

| Action | Function | Implementation |
|--------|----------|---------------|
| Copy | Copies message content to clipboard | `app/components/chat.tsx:764-773` |
| Delete | Removes the message from the conversation | `app/components/chat.tsx:775-784` |
| Resend | Regenerates a response for the message | `app/components/chat.tsx:786-839` |

Sources: [app/components/chat.tsx:764-839]()

### 5.3 Image Support

The chat interface supports uploading and displaying images for vision-capable models:

- Users can upload images via file picker or paste from clipboard
- Images are compressed before sending to the model
- Multiple images (up to 3) can be attached to a single message
- Images are displayed in a grid or individually based on count

Sources: [app/components/chat.tsx:952-1039](), [app/components/chat.tsx:560-566](), [app/components/chat.module.scss:3-44](), [app/components/chat.module.scss:454-512]()

### 5.4 Streaming Responses

The interface supports streaming responses from the LLM:

1. Model generates tokens incrementally
2. Each token is immediately displayed in the UI
3. User can stop generation at any point
4. Special handling is provided for unfinished responses

Sources: [app/components/chat.tsx:713-716](), [app/components/chat.tsx:719-745]()

## 6. Integration with State Management

The Chat Interface integrates closely with the application's state management:

```mermaid
graph TD
    subgraph "UI Components"
        ChatUI["Chat Component"]
        InputUI["Input Component"]
        ActionsUI["Actions Component"]
    end
    
    subgraph "State Stores"
        ChatStore["useChatStore"]
        ConfigStore["useAppConfig"]
        PromptStore["usePromptStore"]
        TemplateStore["useTemplateStore"]
    end
    
    ChatUI --> ChatStore
    ChatUI --> ConfigStore
    ChatUI --> TemplateStore
    
    InputUI --> ChatStore
    InputUI --> PromptStore
    InputUI --> ConfigStore
    
    ActionsUI --> ChatStore
    ActionsUI --> ConfigStore
    
    ChatStore --> OnUserInput["onUserInput()"]
    ChatStore --> UpdateSession["updateCurrentSession()"]
    ChatStore --> StopStreaming["stopStreaming()"]
    
    ConfigStore --> ModelConfig["modelConfig"]
    ConfigStore --> UISettings["UI Settings"]
    
    PromptStore --> PromptSearch["search()"]
    TemplateStore --> TemplateAccess["Templates"]
```

Sources: [app/components/chat.tsx:571-604](), [app/components/chat.tsx:842-851]()

## 7. UI Adaptability

The Chat Interface adapts to different screen sizes:

- Responsive layout that adjusts for mobile vs. desktop
- Different component behavior and sizing based on screen width
- Mobile-specific optimizations for input and navigation

Sources: [app/components/chat.tsx:595](), [app/components/chat.module.scss:344-348](), [app/components/chat.module.scss:485-512](), [app/components/chat.module.scss:661-669]()

## Summary

The Chat Interface is the central component of the WebLLM Chat application, providing a rich, interactive experience for conversing with large language models. It combines a clean, user-friendly design with powerful features like Markdown rendering, image support, and real-time streaming responses. The component is tightly integrated with the application's state management system to maintain conversation history and handle user interactions efficiently.

Sources: [app/components/chat.tsx:568-1214]()

---

# Page: Settings Panel

# Settings Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/model-config.tsx](app/components/model-config.tsx)
- [app/constant.ts](app/constant.ts)
- [app/store/config.ts](app/store/config.ts)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



The Settings Panel is a central configuration interface in WebLLM Chat that allows users to customize both the application's appearance and the behavior of language models. This page documents the structure, functionality, and configuration options available through the Settings Panel.

For information about specific model configuration options, see [Model Selection](#4.3). For information about the template system, see [Template System](#4.4).

## Overview

The Settings Panel provides a user-friendly interface for configuring various aspects of the WebLLM Chat application. It is accessible through the `/settings` route and allows users to customize both the UI and model behavior. All settings are persisted to browser storage, ensuring preferences are maintained across sessions.

```mermaid
graph TD
    subgraph "Settings Panel Architecture"
        SettingsRoute["Settings Route"] --> SettingsComponent["Settings Component"]
        SettingsComponent --> UISettings["UI Settings"]
        SettingsComponent --> ModelConfigList["Model Configuration"]
        
        UISettings --> AppConfig["useAppConfig Store"]
        ModelConfigList --> AppConfig
        
        AppConfig --> LocalStorage["localStorage (StoreKey.Config)"]
    end

    style SettingsRoute fill:#f9f,stroke:#333,stroke-width:2px
    style SettingsComponent fill:#f9f,stroke:#333,stroke-width:2px
    style UISettings fill:#ddd,stroke:#333,stroke-width:2px
    style ModelConfigList fill:#ddd,stroke:#333,stroke-width:2px
    style AppConfig fill:#ddd,stroke:#333,stroke-width:2px
    style LocalStorage fill:#ddd,stroke:#333,stroke-width:2px
```

Sources: [app/constant.ts:12-15](), [app/store/config.ts:170-232]()

## Configuration Categories

The Settings Panel is organized into two main categories:

1. **User Interface Settings**: Controls for theme, font size, sidebar width, and other visual aspects
2. **Model Configuration**: Settings for model selection, inference parameters, and client type

```mermaid
graph LR
    subgraph "Settings Panel Structure"
        SettingsPanel["Settings Panel"] --> UISettings["User Interface Settings"]
        SettingsPanel --> ModelConfig["Model Configuration"]
        
        UISettings --> Theme["Theme (Light/Dark/Auto)"]
        UISettings --> FontSize["Font Size"]
        UISettings --> SidebarWidth["Sidebar Width"] 
        UISettings --> OtherUISettings["Other UI Settings"]
        
        ModelConfig --> ModelSelection["Model Selection"]
        ModelConfig --> ClientTypeSelection["Client Type (WebLLM/MLC-LLM API)"]
        ModelConfig --> ModelParameters["Model Parameters"]
        
        ModelParameters --> Temperature["Temperature"]
        ModelParameters --> TopP["Top P"]
        ModelParameters --> MaxTokens["Max Tokens"]
        ModelParameters --> ContextWindow["Context Window Size"]
        ModelParameters --> PenaltySettings["Penalty Settings"]
    end
```

Sources: [app/components/model-config.tsx:20-322](), [app/store/config.ts:52-79]()

## User Interface Settings

The User Interface settings allow customization of the application's appearance and behavior. These settings include:

| Setting | Description | Default Value |
|---------|-------------|---------------|
| Theme | Application color theme (Light/Dark/Auto) | Auto |
| Font Size | Size of text in the application | 14px |
| Sidebar Width | Width of the sidebar panel | 320px |
| Send Preview Bubble | Show message preview bubble | Enabled |
| Tight Border | Reduce UI padding for more compact layout | Disabled |
| Auto Generate Title | Automatically generate titles for new chats | Enabled |

When changed, these settings are immediately applied to the UI and persisted to browser storage using the Zustand store mechanism.

Sources: [app/store/config.ts:102-113]()

## Model Configuration

The Model Configuration section is the most technically complex part of the Settings Panel, allowing users to configure how language models are loaded and run.

### Client Type Selection

Users can choose between two client types:

1. **WebLLM (In-Browser)**: Runs the LLM entirely in the browser using WebGPU
2. **MLC-LLM API (Remote)**: Connects to a remote MLC-LLM API endpoint

```mermaid
flowchart TD
    subgraph "Model Client Types"
        ClientTypeSelection["Client Type Selection"] --> WebLLM["WebLLM (In-Browser)"]
        ClientTypeSelection --> MLCLLMAPI["MLC-LLM API (Remote)"]
        
        WebLLM --> WebGPU["WebGPU API"]
        WebGPU --> BrowserInference["Browser LLM Inference"]
        
        MLCLLMAPI --> EndpointInput["Endpoint URL Input"]
        EndpointInput --> RemoteConnection["Remote API Connection"]
    end
```

Sources: [app/store/config.ts:32-35](), [app/components/model-config.tsx:38-58](), [app/components/model-config.tsx:215-247]()

### Model Selection

The model selection interface allows users to choose from available pre-built models. Models are organized by family (Llama, Phi, Mistral, etc.) and include information about their provider and recommended configuration settings.

When a model is selected, its recommended configuration settings (temperature, top_p, etc.) are automatically applied, but can be further customized by the user.

```mermaid
flowchart TD
    subgraph "Model Selection System"
        ModelSelector["Model Selector"] --> ModelsList["Available Models List"]
        ModelSelector --> ModelDetails["Selected Model Details"]
        
        ModelsList --> FamilyGrouping["Models Grouped by Family"]
        ModelDetails --> ModelMetadata["Model Provider/Size/Quantization"]
        ModelDetails --> RecommendedConfig["Recommended Configuration"]
        
        ModelSelector --> useAppConfig["useAppConfig Store"]
        useAppConfig --> ModelConfigUpdate["Update Model Configuration"]
    end
```

Sources: [app/components/model-config.tsx:62-84](), [app/components/model-config.tsx:248-258](), [app/constant.ts:69-79]()

### Model Parameters

The Settings Panel provides fine-grained controls for tuning the LLM behavior through various parameters:

| Parameter | Description | Range | Purpose |
|-----------|-------------|-------|---------|
| Context Window Size | Maximum token context length | 1K-128K | Controls how much history the model can consider |
| Temperature | Output randomness | 0.0-1.0 | Higher values make output more creative/random |
| Top P | Nucleus sampling threshold | 0.0-1.0 | Controls diversity of generated tokens |
| Max Tokens | Maximum number of tokens to generate | 1024-512000 | Limits response length |
| Presence Penalty | Penalty for new tokens | -2.0-2.0 | Reduces repetition by penalizing new tokens |
| Frequency Penalty | Penalty for token frequency | -2.0-2.0 | Reduces repetition by penalizing frequent tokens |

Each parameter is validated to ensure it falls within acceptable ranges using the `ModalConfigValidator` object.

```mermaid
flowchart LR
    subgraph "Model Parameter Configuration Flow"
        UIControls["UI Input Controls"] --> ParameterValidation["ModalConfigValidator"]
        ParameterValidation --> ConfigUpdate["Update ModelConfig"]
        ConfigUpdate --> StoreUpdate["Update Store"]
        StoreUpdate --> Persistence["localStorage Persistence"]
        StoreUpdate --> ModelBehavior["Affects Model Behavior"]
    end
```

Sources: [app/components/model-config.tsx:87-211](), [app/store/config.ts:146-168](), [app/store/config.ts:208-216]()

## MLC-LLM API Configuration

When using the MLC-LLM API client type, users must configure the endpoint URL to connect to a remote MLC-LLM API server. This is done through a modal dialog that appears when selecting the MLC-LLM API client type or clicking the "Connect" button.

```mermaid
sequenceDiagram
    participant User
    participant SettingsPanel as "Settings Panel"
    participant APIModal as "API Connect Modal"
    participant ConfigStore as "Configuration Store"
    
    User->>SettingsPanel: Select MLC-LLM API client type
    SettingsPanel->>APIModal: Open API connect modal
    User->>APIModal: Enter endpoint URL
    APIModal->>ConfigStore: Save endpoint URL
    APIModal->>ConfigStore: Update client type
    ConfigStore-->>SettingsPanel: Update UI
```

The endpoint URL must be a valid HTTP or HTTPS URL. If the protocol is omitted, "http://" is automatically prepended.

Sources: [app/components/model-config.tsx:259-319](), [app/store/config.ts:48-50]()

## Settings Persistence

All settings are persisted to the browser's localStorage using the Zustand persistence mechanism. The settings are stored under the key `app-config` and are automatically loaded when the application starts.

The configuration store uses versioning to handle migrations when the structure of the configuration changes. This ensures that users' settings are preserved across application updates.

```mermaid
flowchart TD
    subgraph "Settings Persistence System"
        ConfigChange["Configuration Change"] --> StoreUpdate["useAppConfig Store Update"]
        StoreUpdate --> SerializeState["Serialize State"]
        SerializeState --> LocalStorage["localStorage (StoreKey.Config)"]
        
        AppStart["Application Start"] --> LoadState["Load State from Storage"]
        LoadState --> Deserialize["Deserialize State"]
        Deserialize --> MigrationCheck["Check Version/Run Migration"]
        MigrationCheck --> InitializeStore["Initialize Store"]
    end
```

Sources: [app/store/config.ts:170-232](), [app/constant.ts:32-40]()

## Default Configuration

The application provides sensible default values for all settings, which are used when a user accesses the application for the first time or when settings are reset.

Key default settings include:

- Default model: "Llama-3.2-1B-Instruct-q4f32_1-MLC"
- Default temperature: 1.0
- Default top_p: 1.0
- Default theme: Auto
- Default font size: 14px
- Default sidebar width: 320px

The default values are defined in the `DEFAULT_CONFIG` and `DEFAULT_MODEL_CONFIG` objects within the configuration store.

Sources: [app/store/config.ts:81-129](), [app/constant.ts:42-45]()

## Integration with WebLLM Models

The Settings Panel works closely with the WebLLM library to ensure that model configurations are properly applied. When a model is selected, its context window size is automatically set based on the model's capabilities as defined in the `prebuiltAppConfig` from the WebLLM library.

```mermaid
flowchart TD
    subgraph "WebLLM Integration"
        ModelSelection["Model Selection"] --> LookupModelInfo["Lookup Model Information"]
        LookupModelInfo --> DEFAULT_MODELS["DEFAULT_MODELS List"]
        LookupModelInfo --> prebuiltAppConfig["prebuiltAppConfig (WebLLM)"]
        
        LookupModelInfo --> RecommendedConfig["Apply Recommended Configuration"]
        LookupModelInfo --> ContextWindowSize["Set Context Window Size"]
        
        RecommendedConfig --> UpdateModelConfig["Update Model Configuration"]
        ContextWindowSize --> UpdateModelConfig
    end
```

When a user interacts with the chat interface, these settings are used to configure the model inference process, directly affecting response generation.

Sources: [app/store/config.ts:87-100](), [app/constant.ts:1485-1501]()

---

# Page: Model Selection

# Model Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/model-config.tsx](app/components/model-config.tsx)
- [app/components/model-row.module.scss](app/components/model-row.module.scss)
- [app/components/model-row.tsx](app/components/model-row.tsx)
- [app/components/model-select.module.scss](app/components/model-select.module.scss)
- [app/components/model-select.tsx](app/components/model-select.tsx)
- [app/constant.ts](app/constant.ts)
- [app/icons/deepseek.svg](app/icons/deepseek.svg)
- [app/icons/google.svg](app/icons/google.svg)
- [app/icons/meta.svg](app/icons/meta.svg)
- [app/icons/microsoft.svg](app/icons/microsoft.svg)
- [app/store/config.ts](app/store/config.ts)
- [app/utils/model.tsx](app/utils/model.tsx)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



This document describes the model selection system in WebLLM Chat, which allows users to choose and configure language models for inference. The model selection system is a critical component of the user interface that determines which model will process user queries and how it will behave when generating responses.

## Overview of the Model Selection System

The model selection system in WebLLM Chat consists of several interconnected components that enable users to:

1. Choose between local (WebLLM) and remote (MLC-LLM API) model execution
2. Select specific models from organized model families
3. Configure model parameters that affect generation behavior
4. View and select from different quantization variants of the same model

The system integrates with both the WebLLM client for local inference and the MLC-LLM API client for remote inference, as detailed in the [LLM Integration](#5) section.

```mermaid
graph TD
    subgraph "User Interface"
        ModelSelect["ModelSelect Component"]
        ModelRow["ModelRow Component"]
        ModelConfig["ModelConfigList Component"]
    end

    subgraph "State Management"
        AppConfig["useAppConfig Store"]
        ModelConfigState["ModelConfig Object"]
    end

    subgraph "Data Sources"
        ModelConstants["Model Constants"]
        ModelUtils["Model Utility Functions"]
    end

    User([User]) --> ModelConfig
    ModelConfig -- "Opens model selector" --> ModelSelect
    ModelSelect -- "Displays model variants" --> ModelRow
    
    ModelSelect -- "Reads available models" --> AppConfig
    ModelRow -- "User selects model" --> AppConfig
    ModelConfig -- "Updates configuration" --> AppConfig
    
    AppConfig -- "Stores/updates" --> ModelConfigState
    ModelConstants -- "Provides default models" --> AppConfig
    ModelUtils -- "Processes model data" --> ModelSelect
```

Sources: [app/components/model-select.tsx](), [app/components/model-row.tsx](), [app/components/model-config.tsx](), [app/store/config.ts]()

## Model Client Types

WebLLM Chat supports two types of model clients that determine how and where model inference is performed:

```mermaid
graph TB
    subgraph "Model Client Selection"
        ClientSelector["Client Type Selector"]
        ClientSelector --> WebLLM["WebLLM (In-Browser)"]
        ClientSelector --> MLCLLM["MLC-LLM API (Remote)"]
        
        WebLLM --> LocalModels["Local Model Selection"]
        MLCLLM --> RemoteConfig["Endpoint Configuration"]
        RemoteConfig --> RemoteModels["Remote Model Selection"]
        
        LocalModels --> ModelParams["Model Parameters"]
        RemoteModels --> ModelParams
    end
```

Sources: [app/components/model-config.tsx:38-58](), [app/store/config.ts:32-35]()

### WebLLM (In-Browser Inference)

The WebLLM client executes models directly in the browser using WebGPU. When this option is selected, users can:

1. Choose from available models optimized for browser execution
2. Configure full set of model parameters (temperature, top_p, context window size, etc.)
3. Access various quantization formats of the same model

### MLC-LLM API (Remote Inference)

The MLC-LLM API client connects to a remote endpoint to perform inference. When this option is selected:

1. Users must configure an API endpoint URL
2. Models are still selected locally but inference occurs on the remote server
3. The same parameter configurations are available

The client type is stored in the `modelClientType` property of the application configuration and defaults to WebLLM.

```typescript
// Client types enum from app/store/config.ts
export enum ModelClient {
  WEBLLM = "webllm",
  MLCLLM_API = "mlc-llm-api",
}
```

Sources: [app/components/model-config.tsx:60-247](), [app/store/config.ts:32-35]()

## Model Selection Interface

The model selection interface provides an organized way to browse and select from available models, grouped by model family and variant.

```mermaid
graph TD
    subgraph "Model Selection UI"
        ModelSelect["ModelSelect Component"] --> SearchInput["Search Input"]
        ModelSelect --> FamilyFilter["Model Family Filter"]
        ModelSelect --> ModelList["Model List"]
        
        ModelList --> ModelRow["ModelRow (for each model family)"]
        ModelRow --> ModelSummary["Model Summary"]
        ModelRow --> ModelVariants["Model Variants (expandable)"]
        
        ModelSummary -- "Click to expand" --> ModelVariants
        ModelVariants -- "Click variant" --> SelectModel["Select Model Action"]
    end

    FamilyFilter -- "Filter by" --> ModelFamily["Model Family (e.g., Llama, Phi, Mistral)"]
    SearchInput -- "Filter by" --> SearchTerm["Search Term"]

    SelectModel --> UpdateConfig["Update App Configuration"]
```

Sources: [app/components/model-select.tsx](), [app/components/model-row.tsx]()

### Model Organization

Models in WebLLM Chat are organized into families and variants:

1. **Model Families**: Models are grouped by their base architecture or provider (e.g., Llama, Phi, Mistral)
2. **Model Variants**: Each model may have multiple variants with different quantization formats

The `ModelSelect` component provides:

- Search functionality to filter models by name
- Family filters to show only models from specific families
- Collapsible groups to manage the display of model variants

```typescript
// Sample model record structure from app/constant.ts
{
  name: "Phi-3.5-mini-instruct-q4f16_1-MLC",
  display_name: "Phi",
  provider: "Microsoft",
  family: ModelFamily.PHI,
  recommended_config: {
    temperature: 1,
    presence_penalty: 0,
    frequency_penalty: 0,
    top_p: 1,
  },
}
```

Sources: [app/components/model-select.tsx:60-256](), [app/constant.ts:82-1101]()

### Model Variant Naming Convention

Model variants follow a consistent naming pattern that encodes important information:

```mermaid
graph LR
    FullName["Full Model Name"] --> BaseName["Base Model Name"]
    FullName --> QuantBadge["Quantization Badge"]
    
    BaseName --> ModelFamily["Model Family"]
    BaseName --> ModelSize["Model Size"]
    BaseName --> ModelType["Model Type"]
    
    QuantBadge --> QuantBits["Quantization Bits (q4/q0)"]
    QuantBadge --> DataFormat["Data Format (f16/f32)"]
    QuantBadge --> Other["Other Metadata"]
```

For example, in the model name `Phi-3.5-mini-instruct-q4f16_1-MLC`:
- `Phi-3.5-mini-instruct` is the base model identifier
- `q4f16_1` indicates 4-bit quantization with 16-bit floating point format
- `MLC` indicates it's packaged for MLC-LLM

The UI extracts these components to present a clean, organized interface when selecting models.

Sources: [app/components/model-select.tsx:90-112](), [app/components/model-row.tsx:20-69]()

## Model Configuration Parameters

Models in WebLLM Chat can be configured with several parameters that affect the generation process:

### Parameter Types

| Parameter | Description | Range | Default |
|-----------|-------------|-------|---------|
| Temperature | Controls randomness of outputs | 0.0 - 2.0 | 1.0 |
| Top P | Controls diversity via nucleus sampling | 0.0 - 1.0 | 1.0 |
| Max Tokens | Maximum number of tokens to generate | 1024 - 512000 | 4000 |
| Context Window Size | Maximum number of tokens for context | 1024 - 131072 | 4096 |
| Presence Penalty | Reduces repetition of topics | -2.0 - 2.0 | 0.0 |
| Frequency Penalty | Reduces repetition of specific phrases | -2.0 - 2.0 | 0.0 |

```mermaid
graph TD
    subgraph "Model Parameter Configuration"
        ModelConfig["ModelConfig Object"]
        
        ModelConfig --> Temperature["Temperature (0-2)"]
        ModelConfig --> TopP["Top P (0-1)"]
        ModelConfig --> MaxTokens["Max Tokens"]
        ModelConfig --> ContextWindow["Context Window Size"]
        ModelConfig --> PresencePenalty["Presence Penalty (-2 to 2)"]
        ModelConfig --> FrequencyPenalty["Frequency Penalty (-2 to 2)"]
        
        Temperature -- "Affects" --> Randomness["Output Randomness"]
        TopP -- "Affects" --> Diversity["Output Diversity"]
        MaxTokens -- "Limits" --> ResponseLength["Response Length"]
        ContextWindow -- "Determines" --> MemoryScope["Memory Scope"]
        PresencePenalty -- "Reduces" --> TopicRepetition["Topic Repetition"]
        FrequencyPenalty -- "Reduces" --> PhraseRepetition["Phrase Repetition"]
    end
```

Sources: [app/components/model-config.tsx:114-211](), [app/store/config.ts:37-50](), [app/store/config.ts:146-168]()

### Parameter Configuration in UI

The `ModelConfigList` component provides UI controls for configuring these parameters:

- Sliders for parameters with continuous ranges (Temperature, Top P, Penalties)
- Dropdown for Context Window Size selection
- Number input for Max Tokens

Each model comes with recommended default parameter values defined in its model record. When a user selects a model, these recommended values are automatically applied.

Sources: [app/components/model-config.tsx:114-211](), [app/store/config.ts:177-188]()

## Model Data Structure and State Management

The model data and configuration state is managed through the application's store system using Zustand.

```mermaid
graph LR
    subgraph "Model Data Flow"
        ModelConstants["DEFAULT_MODELS Constant"] --> AppConfigStore["useAppConfig Store"]
        AppConfigStore --> ModelConfigObj["ModelConfig Object"]
        ModelConfigObj --> UIComponents["UI Components"]
        UIComponents -- "User Interaction" --> UpdateConfig["Update Config Action"]
        UpdateConfig --> AppConfigStore
    end
    
    subgraph "ModelConfig Structure"
        ModelObj["ModelConfig"] --> ModelName["model: string"]
        ModelObj --> ModelParams["Parameter Values"]
        ModelObj --> EndpointConfig["mlc_endpoint: string"]
    end
```

Sources: [app/store/config.ts:37-50](), [app/store/config.ts:170-217]()

### Model Records Storage

Model information is stored in the application's configuration store:

1. **Model Records**: The available models are stored in the `models` array of the configuration store
2. **Model Config**: The currently selected model and its parameters are stored in the `modelConfig` object
3. **Client Type**: The selected client type is stored in the `modelClientType` property

When a user selects a new model, the `selectModel` action is triggered, which:

1. Updates the selected model name
2. Applies the recommended parameter configuration for that model
3. Persists the changes to localStorage

```typescript
// Example of selectModel action from app/store/config.ts
selectModel(model: Model) {
  const config = DEFAULT_MODELS.find((m) => m.name === model);
  
  set((state) => ({
    ...state,
    modelConfig: {
      ...state.modelConfig,
      model,
      ...(config?.recommended_config || {}),
    },
  }));
}
```

Sources: [app/store/config.ts:170-217](), [app/constant.ts:82-1101]()

## Default Models and Configurations

WebLLM Chat comes with a comprehensive list of pre-configured models defined in the `DEFAULT_MODELS` constant. These models span multiple families and size variants, including:

- Llama family (Meta)
- Phi family (Microsoft)
- Mistral family (Mistral AI)
- Gemma family (Google)
- Qwen family (Alibaba)
- And others (SmolLM, WizardMath, StableLM, etc.)

Each model record includes:
- Name identifier
- Display name
- Provider information
- Model family classification
- Recommended parameter configuration

The default configuration is applied when the application is first used or when the configuration is reset.

Sources: [app/constant.ts:82-1101](), [app/store/config.ts:81-100](), [app/store/config.ts:102-129]()

## Model Selection Process Flow

The complete process of selecting and configuring a model involves several components working together:

```mermaid
sequenceDiagram
    participant User
    participant ModelConfigList as "ModelConfigList Component"
    participant ModelSelect as "ModelSelect Component"
    participant AppConfig as "useAppConfig Store"
    
    User->>ModelConfigList: Click model selection dropdown
    ModelConfigList->>ModelSelect: Open model selector (setShowModelSelector)
    ModelSelect->>ModelSelect: Display available models grouped by family
    
    User->>ModelSelect: Apply filters/search
    ModelSelect->>ModelSelect: Update filtered models list
    
    User->>ModelSelect: Expand model family
    ModelSelect->>ModelSelect: Toggle expanded state for family
    
    User->>ModelSelect: Select specific model variant
    ModelSelect->>AppConfig: Call onSelectModel with model name
    AppConfig->>AppConfig: Update modelConfig with selected model
    AppConfig->>AppConfig: Apply recommended parameters for model
    
    ModelSelect->>ModelConfigList: Close selector (onClose)
    ModelConfigList->>User: Show updated model selection
    
    User->>ModelConfigList: Adjust model parameters
    ModelConfigList->>AppConfig: Update parameters (updateModelConfig)
    AppConfig->>AppConfig: Validate and store parameters
```

Sources: [app/components/model-config.tsx:20-322](), [app/components/model-select.tsx:60-256](), [app/store/config.ts:170-217]()

## Integration with LLM Client

The selected model and configuration are used by the appropriate LLM client based on the selected client type:

- For WebLLM, the configuration is passed to the WebLLM client for local inference
- For MLC-LLM API, the configuration along with the endpoint URL is used to communicate with the remote API

The model selection process ensures that the application always has a valid model configuration that can be used by either client type.

Sources: [app/components/model-config.tsx:20-322](), [app/store/config.ts:32-35]()

---

# Page: Template System

# Template System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/template.tsx](app/components/template.tsx)
- [app/store/template.ts](app/store/template.ts)
- [app/templates/en.ts](app/templates/en.ts)
- [app/templates/index.ts](app/templates/index.ts)
- [app/templates/typing.ts](app/templates/typing.ts)

</details>



## Purpose and Scope

The Template System provides a framework for creating, managing, and applying predefined conversation contexts when interacting with language models in WebLLM Chat. Templates define initial messages and instructions that shape AI behavior, effectively serving as conversation starters or guidance frameworks. The system supports both built-in templates for common use cases and user-created templates for customized interactions.

## Template Data Structure

The core data structure is the `Template` type defined in the template store:

```typescript
export type Template = {
  id: string;                     // Unique identifier
  createdAt: number;              // Creation timestamp
  avatar: string;                 // Icon/emoji representing the template
  name: string;                   // Display name
  hideContext?: boolean;          // Option to hide context in conversations
  context: ChatMessage[];         // Array of initial messages
  syncGlobalConfig?: boolean;     // Whether to sync with global config
  lang: Lang;                     // Language of the template
  builtin: boolean;               // Whether it's built-in or user-created
};
```

The most important component is the `context` array, which contains a series of chat messages that define the initial state of a conversation. These messages can have different roles (system, user, assistant) and guide the AI's behavior.

Sources: [app/store/template.ts:9-19]()

## Template System Architecture

### Template System Components and Data Flow

```mermaid
graph TD
    subgraph "Data Models"
        Template["Template"]
        Template -->|"contains"| Context["ChatMessage[]"]
        Template -->|"has properties"| TProps["id, name, avatar, hideContext"]
        Context -->|"has"| Roles["system/user/assistant roles"]
    end
    
    subgraph "State Management"
        TempStore["useTemplateStore"]
        TempStore -->|"persists"| LocalStore["localStorage (StoreKey.Templates)"]
        TempStore -->|"provides"| CRUD["create/update/delete/get methods"]
        BuiltinStore["BUILTIN_TEMPLATE_STORE"]
        BuiltinStore -->|"loads"| ENTemp["EN_TEMPLATES"]
        TempStore -->|"includes"| BuiltinStore
    end
    
    subgraph "UI Components"
        TPage["TemplatePage"]
        TConfig["TemplateConfig"]
        CPrompts["ContextPrompts"]
        TAvatar["TemplateAvatar"]
        
        TPage -->|"uses"| TConfig
        TConfig -->|"manages"| CPrompts
        TConfig -->|"uses"| TAvatar
    end
    
    subgraph "Chat Integration"
        TempSelect["Template Selection"]
        ChatInit["Chat Initialization"]
        AIBehavior["AI Behavior Configuration"]
        
        TempSelect -->|"triggers"| ChatInit
        ChatInit -->|"applies"| Context
        Context -->|"influences"| AIBehavior
    end
    
    TempStore <-->|"interacts with"| TPage
    Template <-->|"managed by"| TempStore
    TPage -->|"triggers"| TempSelect
```

Sources: [app/store/template.ts:1-91](), [app/components/template.tsx:17-28]()

### Code Structure to UI Relationship

```mermaid
graph TD
    subgraph "Core Files"
        StoreFile["app/store/template.ts"]
        CompFile["app/components/template.tsx"]
        IndexFile["app/templates/index.ts"]
        LangFile["app/templates/en.ts"]
        TypeFile["app/templates/typing.ts"]
    end
    
    subgraph "Type Definitions"
        TempType["Template type"]
        BuiltinType["BuiltinTemplate type"]
        
        TypeFile -->|"defines"| BuiltinType
        StoreFile -->|"defines"| TempType
    end
    
    subgraph "State Management"
        Store["useTemplateStore"]
        DefaultTemp["createEmptyTemplate()"]
        BITS["BUILTIN_TEMPLATE_STORE"]
        
        StoreFile -->|"exports"| Store
        StoreFile -->|"exports"| DefaultTemp
        IndexFile -->|"exports"| BITS
    end
    
    subgraph "UI Components"
        TPage["TemplatePage"]
        TConfig["TemplateConfig"]
        CPrompts["ContextPrompts"]
        CPItem["ContextPromptItem"]
        TAvatar["TemplateAvatar"]
        
        CompFile -->|"exports"| TPage
        CompFile -->|"exports"| TConfig
        CompFile -->|"exports"| CPrompts
        CompFile -->|"exports"| TAvatar
        CPrompts -->|"uses"| CPItem
    end
    
    subgraph "Built-in Data"
        ENTempls["EN_TEMPLATES"]
        LangFile -->|"exports"| ENTempls
        ENTempls -->|"loaded by"| BITS
    end
    
    TempType -->|"used by"| Store
    TempType -->|"used by"| TPage
    TempType -->|"used by"| TConfig
    BuiltinType -->|"extends"| TempType
    Store -->|"used by"| TPage
    Store -->|"used by"| TConfig
```

Sources: [app/store/template.ts:1-91](), [app/components/template.tsx:1-575](), [app/templates/index.ts:1-25](), [app/templates/typing.ts:1-5]()

## State Management

Templates are managed through the `useTemplateStore` Zustand store which provides methods for creating, updating, retrieving, and deleting templates. The store persists templates in the browser's localStorage.

Key functions in the template store:

| Function | Description |
|----------|-------------|
| `create()` | Creates a new template with optional initial values |
| `updateTemplate()` | Updates an existing template |
| `delete()` | Removes a template by ID |
| `get()` | Retrieves a specific template by ID |
| `getAll()` | Gets all templates (combines user templates and built-in ones) |
| `search()` | Searches for templates by name |

Default and empty templates are created using the `createEmptyTemplate()` function, which generates a template with a default avatar and empty context.

Sources: [app/store/template.ts:39-91](), [app/store/template.ts:28-37]()

## Built-in Templates

The system includes predefined templates for common use cases. These are stored in the `BUILTIN_TEMPLATE_STORE` and are assigned IDs starting from `BUILTIN_TEMPLATE_ID` (100000).

Common built-in templates include:

| Template | Purpose |
|----------|---------|
| GitHub Copilot | Emulates the GitHub Copilot AI programming assistant |
| Prompt Improvement | Guides users through refining and optimizing prompts |
| CAN (Code Anything Now) | Provides specialized coding assistance |
| Expert | Creates an expert-level ChatGPT prompt engineer |

Each built-in template includes predefined context messages that guide the AI to behave in specific ways.

Sources: [app/templates/index.ts:9-25](), [app/templates/en.ts:3-94]()

## User Interface Components

The Template System provides several UI components for managing templates:

### TemplatePage

The main interface for managing templates. It allows users to:
- List all templates (built-in and user-created)
- Create new templates
- Edit existing templates
- Clone built-in templates
- Import and export templates as JSON files
- Search templates by name

Sources: [app/components/template.tsx:345-575]()

### TemplateConfig

Component for editing template properties including:
- Context messages
- Avatar selection
- Name editing
- Context visibility settings

Sources: [app/components/template.tsx:78-152]()

### ContextPrompts

Interface for adding, editing, and reordering context messages within a template. Features include:
- Drag-and-drop reordering
- Role selection (system, user, assistant)
- Message content editing
- Adding and removing messages

Sources: [app/components/template.tsx:219-343]()

### TemplateAvatar

Component that displays the template's avatar (custom emoji or default model avatar).

Sources: [app/components/template.tsx:70-76]()

## Context Messages

Each template contains an array of context messages that define the initial conversation state. Messages can have different roles:

- **System**: Provides instructions to the AI about how to behave
- **User**: Simulates user input to guide the conversation
- **Assistant**: Simulates AI responses to establish patterns

The first message in a template context is commonly a system message that sets the overall behavior of the AI. Subsequent messages can establish a conversation pattern.

Sources: [app/components/template.tsx:154-217](), [app/templates/en.ts:4-94]()

## Template Usage Flow

```mermaid
sequenceDiagram
    participant User
    participant TP as "TemplatePage"
    participant TS as "useTemplateStore"
    participant CS as "useChatStore"
    participant Chat as "Chat Interface"
    
    User->>TP: Select or create template
    alt Create New Template
        User->>TP: Click "Create"
        TP->>TS: create()
        TS-->>TP: Return new template
        User->>TP: Edit template details and context
        TP->>TS: updateTemplate()
    else Use Existing Template
        TP->>TS: getAll()
        TS-->>TP: Return templates
        TP->>User: Display template list
    end
    
    User->>TP: Click "Chat" on template
    TP->>CS: newSession(template)
    CS-->>Chat: Initialize chat with template context
    Chat-->>User: Display new chat interface
    
    User->>Chat: Send message
    Note over Chat: AI response influenced by template context
```

Sources: [app/components/template.tsx:487-490]()

## Import/Export Functionality

Templates can be exported as JSON files and imported from JSON files, facilitating template sharing:

1. **Export**: 
   - Export a single template via the edit modal
   - Export all templates via the main template page

2. **Import**:
   - Import from JSON files containing either a single template or an array of templates
   - Imported templates are added to the user's template store

Sources: [app/components/template.tsx:379-403](), [app/components/template.tsx:538-550]()

## Drag-and-Drop Context Ordering

The `ContextPrompts` component uses the `@hello-pangea/dnd` library to implement drag-and-drop functionality for reordering context messages within a template. This allows users to easily adjust the sequence of messages to achieve the desired AI behavior.

The reordering logic also enforces that only the first message can have the "system" role; if a "system" message is moved to a non-first position, it's automatically converted to an "assistant" role.

Sources: [app/components/template.tsx:63-68](), [app/components/template.tsx:248-265](), [app/components/template.tsx:270-314]()

## Integration with Chat System

When a user selects a template to create a new chat, the template's context messages are used to initialize the conversation. This integration happens via the `newSession()` method of the chat store, which takes a template as its argument.

The template's context messages establish the initial behavior pattern for the AI, influencing how it responds to user inputs throughout the conversation.

Sources: [app/components/template.tsx:487-490]()

## Summary

The Template System provides a powerful way to customize AI behavior in WebLLM Chat through predefined conversation contexts. By managing templates, users can create specialized AI assistants for different purposes, share their configurations, and quickly switch between different interaction modes. The system's combination of built-in templates and user customization offers both convenience and flexibility.

---

# Page: Export System

# Export System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/exporter.module.scss](app/components/exporter.module.scss)
- [app/components/exporter.tsx](app/components/exporter.tsx)
- [app/components/message-selector.module.scss](app/components/message-selector.module.scss)
- [app/components/message-selector.tsx](app/components/message-selector.tsx)

</details>



The Export System enables users to export their chat conversations from WebLLM Chat in various formats, including text (Markdown), image (PNG), and JSON. This document details the components, workflow, and implementation of the chat export functionality.

## 1. System Overview

The Export System is implemented as a modal dialog that guides users through a two-step process: selecting messages and configuring export options, followed by previewing and exporting the content.

```mermaid
graph TD
    subgraph "Export System Components"
        ExportMessageModal["ExportMessageModal"]
        MessageExporter["MessageExporter"]
        MessageSelector["MessageSelector"]
        
        ExportPreviewers{{"Format Previewers"}}
        MarkdownPreviewer["MarkdownPreviewer"]
        ImagePreviewer["ImagePreviewer"]
        JsonPreviewer["JsonPreviewer"]
        
        PreviewActions["PreviewActions"]
    end
    
    User -->|"Opens Export Modal"| ExportMessageModal
    ExportMessageModal -->|"Contains"| MessageExporter
    MessageExporter -->|"Uses"| MessageSelector
    MessageExporter -->|"Renders based on format"| ExportPreviewers
    
    ExportPreviewers -->|"For text format"| MarkdownPreviewer
    ExportPreviewers -->|"For image format"| ImagePreviewer
    ExportPreviewers -->|"For JSON format"| JsonPreviewer
    
    MarkdownPreviewer -->|"Contains"| PreviewActions
    ImagePreviewer -->|"Contains"| PreviewActions
    JsonPreviewer -->|"Contains"| PreviewActions
    
    PreviewActions -->|"Copy/Download/Share"| User
```

Sources:
- [app/components/exporter.tsx:47-71]()
- [app/components/exporter.tsx:138-254]()
- [app/components/exporter.tsx:256-299]()
- [app/components/exporter.tsx:313-471]()
- [app/components/exporter.tsx:473-508]()
- [app/components/exporter.tsx:510-549]()

## 2. Component Structure

The export system consists of several interconnected React components that handle different aspects of the export process:

| Component | Purpose | File Location |
|-----------|---------|--------------|
| `ExportMessageModal` | Container modal for the export UI | [app/components/exporter.tsx:47-71]() |
| `MessageExporter` | Core component managing the export workflow | [app/components/exporter.tsx:138-254]() |
| `MessageSelector` | UI for selecting messages to export | [app/components/message-selector.tsx:68-238]() |
| `MarkdownPreviewer` | Generates and previews Markdown exports | [app/components/exporter.tsx:473-508]() |
| `ImagePreviewer` | Generates and previews image exports | [app/components/exporter.tsx:313-471]() |
| `JsonPreviewer` | Generates and previews JSON exports | [app/components/exporter.tsx:510-549]() |
| `PreviewActions` | UI for export actions (copy/download) | [app/components/exporter.tsx:256-299]() |

## 3. Export Workflow

The export process follows a two-step workflow managed by the `useSteps` hook:

```mermaid
sequenceDiagram
    participant User
    participant Modal as "ExportMessageModal"
    participant Exporter as "MessageExporter"
    participant Selector as "MessageSelector"
    participant Preview as "Format Previewer"
    participant Actions as "PreviewActions"
    
    User->>Modal: Open export modal
    Modal->>Exporter: Initialize exporter
    
    Note over Exporter: Step 1: Select
    Exporter->>Selector: Display message selector
    User->>Selector: Select messages
    User->>Exporter: Choose format (text/image/JSON)
    User->>Exporter: Configure options (include context)
    User->>Exporter: Proceed to preview
    
    Note over Exporter: Step 2: Preview
    Exporter->>Preview: Generate preview based on format
    Preview->>Actions: Display actions (copy/download)
    User->>Actions: Copy or download exported content
```

Sources:
- [app/components/exporter.tsx:74-94]() - `useSteps` hook
- [app/components/exporter.tsx:96-136]() - `Steps` component
- [app/components/exporter.tsx:139-148]() - Step definitions

## 4. Message Selection System

The `MessageSelector` component allows users to select which messages to include in the export:

```mermaid
graph TD
    subgraph "MessageSelector"
        SearchInput["Search Input Field"]
        SelectionActions["Selection Actions"]
        MessageList["Message List"]
        
        SelectAll["Select All Button"]
        SelectLatest["Select Latest Button"]
        ClearSelection["Clear Button"]
        
        SelectionActions --- SelectAll
        SelectionActions --- SelectLatest
        SelectionActions --- ClearSelection
    end
    
    ChatStore["useChatStore"] -->|"Provides messages"| MessageList
    SearchInput -->|"Filters"| MessageList
    MessageList -->|"Click to select"| Selection["selection: Set<string>"]
    SelectAll -->|"Adds all IDs"| Selection
    SelectLatest -->|"Adds latest N IDs"| Selection
    ClearSelection -->|"Clears IDs"| Selection
    
    useShiftRange["useShiftRange() Hook"] -->|"Range selection"| Selection
    Selection -->|"Selected message IDs"| MessageExporter["MessageExporter"]
```

Sources:
- [app/components/message-selector.tsx:54-66]() - `useMessageSelector` hook
- [app/components/message-selector.tsx:68-238]() - `MessageSelector` component
- [app/components/message-selector.tsx:12-52]() - `useShiftRange` hook
- [app/components/message-selector.tsx:148-188]() - Selection actions

The message selector offers several selection features:
- Text search to filter messages
- Select all/latest/none buttons
- Shift+Click to select ranges of messages
- Individual message selection by clicking

## 5. Export Formats

The system supports three export formats, each implemented by a dedicated previewer component:

### 5.1 Text Export (Markdown)

```mermaid
graph LR
    Messages["Selected Messages"] --> MarkdownConverter["Format as Markdown"]
    MarkdownConverter --> MdText["mdText variable"]
    MdText --> CopyFunc["copy() function"]
    MdText --> DownloadFunc["download() function"]
    CopyFunc -->|"Uses"| copyToClipboard["copyToClipboard() utility"]
    DownloadFunc -->|"Uses"| downloadAs["downloadAs() utility"]
```

Sources:
- [app/components/exporter.tsx:473-508]() - `MarkdownPreviewer` component
- [app/components/exporter.tsx:477-487]() - Markdown text generation

The Markdown export formats each message with role headers and message content, preceded by the conversation topic as a top-level heading.

### 5.2 Image Export

```mermaid
graph LR
    Messages["Selected Messages"] --> StyledHTML["Styled HTML in previewRef"]
    StyledHTML -->|"Using html-to-image"| toBlob["toBlob() for copy"]
    StyledHTML -->|"Using html-to-image"| toPng["toPng() for download"]
    toBlob --> ClipboardItem["ClipboardItem API"]
    toPng --> DownloadLink["Download link"]
```

Sources:
- [app/components/exporter.tsx:313-471]() - `ImagePreviewer` component
- [app/components/exporter.tsx:324-346]() - Copy implementation
- [app/components/exporter.tsx:350-371]() - Download implementation
- [app/components/exporter.module.scss:104-279]() - Styling for image export

The image export renders a styled HTML representation of the conversation and converts it to a PNG image using the html-to-image library.

### 5.3 JSON Export

```mermaid
graph LR
    Messages["Selected Messages"] --> JsonObject["msgs JSON object"]
    JsonObject --> MdText["Markdown-wrapped JSON"]
    JsonObject --> MinifiedJson["minifiedJson"]
    MdText -->|"Displayed in UI"| MarkdownComponent["Markdown component"]
    MinifiedJson -->|"For copying"| CopyFunc["copy() function"]
    JsonObject -->|"For download"| DownloadFunc["download() function"]
```

Sources:
- [app/components/exporter.tsx:510-549]() - `JsonPreviewer` component
- [app/components/exporter.tsx:514-525]() - JSON structure creation

The JSON export creates a structured data representation of the conversation with proper roles and content formatting.

## 6. Export Configuration

The `MessageExporter` component maintains the export configuration state:

```typescript
const [exportConfig, setExportConfig] = useState({
  format: "image" as ExportFormat,
  includeContext: true,
});
```

Sources:
- [app/components/exporter.tsx:154-157]() - Export configuration state
- [app/components/exporter.tsx:208-241]() - Export configuration UI

Users can configure:
- Export format (text, image, JSON)
- Whether to include conversation context messages
- Which specific messages to include via the message selector

## 7. Preview Actions

The `PreviewActions` component provides buttons for actions on the exported content:

```mermaid
graph TD
    PreviewActions["PreviewActions Component"]
    
    CopyButton["Copy Button"]
    DownloadButton["Download Button"]
    ShareButton["Share Button"]
    
    PreviewActions --- CopyButton
    PreviewActions --- DownloadButton
    PreviewActions --- ShareButton
    
    CopyButton -->|"Invokes"| CopyFunction["Format-specific copy function"]
    DownloadButton -->|"Invokes"| DownloadFunction["Format-specific download function"]
    ShareButton -->|"Future functionality"| SharePlaceholder["(Placeholder)"]
```

Sources:
- [app/components/exporter.tsx:256-299]() - `PreviewActions` component

Each previewer component implements format-specific implementations of copy and download functionality that are triggered by these action buttons.

## 8. HTML-to-Image Conversion

For image exports, the system uses the html-to-image library to convert rendered HTML to an image:

```mermaid
graph TD
    PreviewRef["previewRef (React ref)"] -->|"References"| HTMLElement["DOM Element"]
    HTMLElement -->|"Passed to"| ToImage["html-to-image functions"]
    ToImage -->|"toBlob() for copy"| BlobResult["Image Blob"]
    ToImage -->|"toPng() for download"| DataURL["Data URL string"]
    
    BlobResult -->|"Used with"| ClipboardAPI["Clipboard API"]
    DataURL -->|"Assigned to"| DownloadLink["a.href & a.download"]
```

Sources:
- [app/components/exporter.tsx:322-323]() - Preview reference
- [app/components/exporter.tsx:328-345]() - toBlob implementation
- [app/components/exporter.tsx:356-367]() - toPng implementation
- [app/components/exporter.tsx:35]() - Library import

This conversion process allows users to generate visual snapshots of their conversations that preserve styling and visual elements.

## 9. Integration with Store System

The Export System integrates with the application's store system to access chat data:

```mermaid
graph TD
    UseChatStore["useChatStore() Hook"] -->|"Provides"| CurrentSession["Current Chat Session"]
    CurrentSession -->|"Messages"| MessageSelector["MessageSelector"]
    CurrentSession -->|"Template"| Previewer["Format Previewers"]
    
    UseAppConfig["useAppConfig() Hook"] -->|"Provides"| ModelConfig["Model Configuration"]
    UseAppConfig -->|"Provides"| FontSize["Font Size Setting"]
    
    ModelConfig -->|"Displayed in"| ImageExport["Image Export"]
    FontSize -->|"Used in"| MarkdownComponent["Markdown Rendering"]
```

Sources:
- [app/components/exporter.tsx:2]() - Store imports
- [app/components/exporter.tsx:165-166]() - Store usage in `MessageExporter`
- [app/components/exporter.tsx:320-321]() - Store usage in `ImagePreviewer`

The export system uses the application store to access the current chat session, messages, and configuration settings required for generating exports.

Sources:
- [app/components/exporter.tsx:2]()
- [app/components/message-selector.tsx:2]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/client/api.ts](app/client/api.ts)
- [app/client/webllm.ts](app/client/webllm.ts)
- [app/store/chat.ts](app/store/chat.ts)

</details>



This document explains how the WebLLM Chat application integrates with Large Language Models (LLMs). It covers the client architecture, implementation details, message flow, and configuration options. For information about specific client implementations, see [WebLLM Client](#5.1) and [MLC-LLM API Client](#5.2).

## LLM Client Architecture

The system employs a common abstraction for LLM integrations while providing multiple concrete implementations. This architecture allows the chat application to work with both in-browser inference (via WebGPU) and remote API-based inference.

```mermaid
graph TD
    subgraph "Client Interface"
        LLMApi["LLMApi Abstract Class"]
    end
    
    subgraph "Implementations"
        WebLLMApi["WebLLMApi Class"]
        MLCLLMApi["MLC-LLM API Client"]
        
        LLMApi --> WebLLMApi
        LLMApi --> MLCLLMApi
    end
    
    subgraph "Runtime Engines"
        ServiceWorkerEngine["ServiceWorkerMLCEngine"]
        WebWorkerEngine["WebWorkerMLCEngine"]
        RemoteAPI["Remote API Endpoint"]
        
        WebLLMApi --> ServiceWorkerEngine
        WebLLMApi --> WebWorkerEngine
        MLCLLMApi --> RemoteAPI
    end
    
    subgraph "Application Integration"
        ChatStore["useChatStore"]
        
        ChatStore --> |"chat(options)"|LLMApi
    end
```

Sources: [app/client/api.ts:72-76](), [app/client/webllm.ts:36-42]()

## Common LLM Interface

All LLM clients implement the `LLMApi` abstract class which defines a unified interface for chat applications to interact with different LLM backends.

```mermaid
classDiagram
    class LLMApi {
        <<abstract>>
        +chat(options: ChatOptions): Promise~void~
        +abort(): Promise~void~
        +models(): Promise~ModelRecord[] | Model[]~
    }
    
    class WebLLMApi {
        -llmConfig?: LLMConfig
        -initialized: boolean
        -webllm: WebLLMHandler
        +constructor(type, logLevel)
        -initModel(onUpdate?): Promise~void~
        +chat(options): Promise~void~
        +abort(): Promise~void~
        +models(): Promise~ModelRecord[]~
    }
    
    LLMApi <|-- WebLLMApi
```

The key components of this interface include:

| Method | Description |
|--------|-------------|
| `chat(options)` | Processes chat messages and returns responses |
| `abort()` | Interrupts ongoing generation |
| `models()` | Returns a list of available models |

Sources: [app/client/api.ts:72-76]()

## Configuration Parameters

The LLM integration is configurable through the `LLMConfig` interface, which supports the following parameters:

| Parameter | Description |
|-----------|-------------|
| `model` | The model identifier to use |
| `cache` | Cache type: "none", "local_storage", or "index_db" |
| `temperature` | Controls randomness (0.0-1.0) |
| `context_window_size` | Maximum context length in tokens |
| `top_p` | Nucleus sampling threshold |
| `stream` | Whether to stream responses token by token |
| `presence_penalty` | Penalize repetition of topics |
| `frequency_penalty` | Penalize repetition of tokens |

Sources: [app/client/api.ts:27-36]()

## Message Flow

The following diagram illustrates the flow of a chat interaction from user input to LLM response:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Chat UI"
    participant Store as "useChatStore"
    participant LLM as "LLM Client (WebLLM/MLC-LLM)"
    participant Engine as "LLM Engine"
    
    User->>UI: Enter message
    UI->>Store: onUserInput(content, llm, images?)
    Store->>Store: Create user ChatMessage
    Store->>Store: Create initial bot ChatMessage
    Store->>Store: getMessagesWithMemory()
    Note right of Store: Combines system prompts, memory, and recent messages
    Store->>LLM: chat(messages, config)
    
    alt If model not initialized
        LLM->>Engine: initModel()
        Engine-->>LLM: Model initialized
    end
    
    LLM->>Engine: chatCompletion(messages)
    
    loop For each token
        Engine-->>LLM: Stream response token
        LLM-->>Store: Call onUpdate callback
        Store-->>UI: Update UI with partial response
    end
    
    Engine-->>LLM: Complete response
    LLM-->>Store: Call onFinish with final response
    Store->>Store: Update stats & summarize if needed
    Store-->>UI: Display final message
```

Sources: [app/store/chat.ts:283-387](), [app/client/webllm.ts:84-139]()

## Context Management

The WebLLM Chat application employs a sophisticated context management system to maximize the effective use of the LLM's context window:

```mermaid
graph TD
    subgraph "Message Context Construction"
        Input["User Input"] --> UserMessage["Format User Message"]
        UserMessage --> GetContext["getMessagesWithMemory()"]
        
        GetContext --> SystemPrompts["System Prompts"]
        GetContext --> LongTermMemory["Long-term Memory\n(Summarized History)"]
        GetContext --> Templates["Context Templates"]
        GetContext --> ShortTermMemory["Short-term Memory\n(Recent Messages)"]
        
        SystemPrompts --> CombinedContext["Combined Context"]
        LongTermMemory --> CombinedContext
        Templates --> CombinedContext
        ShortTermMemory --> CombinedContext
        
        CombinedContext --> TokenCount["Check Token Count"]
        TokenCount --> FinalContext["Final Context for LLM"]
    end
```

Key aspects of context management:

1. **System Prompts**: Default instructions for the model
2. **Long-term Memory**: Summarized history of older conversation parts
3. **Context Templates**: Customizable prompt templates
4. **Short-term Memory**: Most recent messages within token limits

Sources: [app/store/chat.ts:403-487]()

## Multimodal Content Support

The WebLLM Chat application supports multimodal inputs, allowing both text and images to be sent to compatible models:

```mermaid
graph TD
    subgraph "Content Types"
        TextContent["Text Content"]
        ImageContent["Image Content"]
    end
    
    subgraph "Message Construction"
        UserInput["User Input"] --> ContentType{"Has Images?"}
        ContentType -->|"No"| TextOnly["Text-only Message"]
        ContentType -->|"Yes"| MultimodalMsg["Multimodal Message"]
        
        TextContent --> TextOnly
        TextContent --> MultimodalMsg
        ImageContent --> MultimodalMsg
    end
    
    subgraph "Processing"
        TextOnly --> TextProcessing["Text Processing"]
        MultimodalMsg --> MultimodalProcessing["Multimodal Processing"]
    end
    
    TextProcessing --> LLMRequest["LLM Request"]
    MultimodalProcessing --> LLMRequest
```

The `RequestMessage` interface supports both text-only content (as a string) and multimodal content (as an array of content objects):

| Content Type | Structure |
|--------------|-----------|
| Text | Simple string |
| Multimodal | Array of objects with `type`, `text`, or `image_url` properties |

Sources: [app/client/api.ts:10-25](), [app/store/chat.ts:291-316]()

## Chat Interaction Implementation

The core implementation of LLM interaction is in the `onUserInput` method of the `useChatStore`, which handles:

1. Processing user input with templates
2. Creating message objects
3. Building context with memory management
4. Making LLM requests
5. Handling streaming responses

Sources: [app/store/chat.ts:283-387]()

## WebLLM-specific Implementation

The `WebLLMApi` class implements local in-browser inference using WebGPU through two possible engine types:

1. **ServiceWorkerMLCEngine**: Runs in a service worker for better isolation
2. **WebWorkerMLCEngine**: Runs in a web worker as an alternative implementation

Key methods include:
- `initModel`: Loads and initializes the model
- `chat`: Processes chat requests and handles responses
- `chatCompletion`: Manages the actual completion request to the engine

Sources: [app/client/webllm.ts:73-224]()

## Integration with Chat Store

The chat store interacts with LLM clients through these key methods:

| Method | Purpose |
|--------|---------|
| `onUserInput` | Processes user input and sends to LLM |
| `getMessagesWithMemory` | Builds context for LLM requests |
| `summarizeSession` | Creates memory summaries for long conversations |
| `stopStreaming` | Aborts ongoing generations |

This integration allows the application to maintain conversation state independently of the specific LLM client implementation.

Sources: [app/store/chat.ts:283-387](), [app/store/chat.ts:403-487](), [app/store/chat.ts:508-634]()

---

# Page: WebLLM Client

# WebLLM Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/client/api.ts](app/client/api.ts)
- [app/client/mlcllm.ts](app/client/mlcllm.ts)
- [app/client/webllm.ts](app/client/webllm.ts)
- [app/store/chat.ts](app/store/chat.ts)
- [app/worker/service-worker.ts](app/worker/service-worker.ts)
- [app/worker/web-worker.ts](app/worker/web-worker.ts)

</details>



The WebLLM Client is a core component of the WebLLM Chat application that enables local inference of large language models (LLMs) directly in the web browser using WebGPU. This client implements in-browser model execution, eliminating the need for server-side processing and providing enhanced privacy and reduced latency. For information about remote inference via API endpoints, see [MLC-LLM API Client](#5.2).

## 1. Overview

The WebLLM Client provides a consistent implementation of the `LLMApi` interface, allowing the application to interact with locally running LLMs through WebGPU. It supports two worker implementations: Service Worker and Web Worker, depending on browser capability and user preferences.

```mermaid
graph TD
    subgraph "WebLLM Client"
        WebLLMApi["WebLLMApi"]
        Handler["WebLLMHandler"]
        
        WebLLMApi --> Handler
        
        Handler --> ServiceWorkerImpl["ServiceWorkerMLCEngine"]
        Handler --> WebWorkerImpl["WebWorkerMLCEngine"]
    end
    
    subgraph "Browser APIs"
        ServiceWorkerImpl --> ServiceWorkerAPI["Service Worker API"]
        WebWorkerImpl --> WebWorkerAPI["Web Worker API"]
        ServiceWorkerAPI --> WebGPU["WebGPU API"]
        WebWorkerAPI --> WebGPU
    end
    
    subgraph "User Interface"
        ChatStore["useChatStore"]
        ChatStore --> WebLLMApi
    end
    
    WebGPU --> GPU["GPU Hardware"]
```

Sources: [app/client/webllm.ts:1-34](), [app/worker/service-worker.ts:1-21](), [app/worker/web-worker.ts:1-14]()

## 2. Implementation

The WebLLM Client is implemented by the `WebLLMApi` class, which conforms to the `LLMApi` interface. It interacts with the MLC-LLM library via worker threads for model loading and inference.

### 2.1 Class Structure

```mermaid
classDiagram
    class LLMApi {
        <<interface>>
        +chat(options: ChatOptions): Promise~void~
        +abort(): Promise~void~
        +models(): Promise~ModelRecord[]|Model[]~
    }
    
    class WebLLMApi {
        -llmConfig?: LLMConfig
        -initialized: boolean
        -webllm: WebLLMHandler
        +constructor(type, logLevel)
        -initModel(onUpdate?): Promise~void~
        +chat(options: ChatOptions): Promise~void~
        +abort(): Promise~void~
        +models(): Promise~ModelRecord[]~
        -isDifferentConfig(config): boolean
        -chatCompletion(stream, messages, onUpdate?): Promise~object~
    }
    
    LLMApi <|-- WebLLMApi
    
    class WebLLMHandler {
        <<type>>
    }
    
    class ServiceWorkerWebLLMHandler {
        <<type>>
        +type: "serviceWorker"
        +engine: ServiceWorkerMLCEngine
    }
    
    class WebWorkerWebLLMHandler {
        <<type>>
        +type: "webWorker" 
        +engine: WebWorkerMLCEngine
    }
    
    WebLLMHandler <|-- ServiceWorkerWebLLMHandler
    WebLLMHandler <|-- WebWorkerWebLLMHandler
    
    WebLLMApi o-- WebLLMHandler
```

Sources: [app/client/webllm.ts:24-224](), [app/client/api.ts:72-76]()

### 2.2 Worker Types

The WebLLM Client supports two types of workers:

1. **Service Worker**: Provides background processing that can continue even when the application tab is not focused. Implemented through `ServiceWorkerMLCEngine`.

2. **Web Worker**: Provides dedicated thread processing while the application tab is active. Implemented through `WebWorkerMLCEngine`.

The selection between these workers is made at the time of client instantiation.

Sources: [app/client/webllm.ts:40-70](), [app/worker/service-worker.ts:1-21](), [app/worker/web-worker.ts:1-14]()

## 3. Initialization Process

The WebLLM Client requires initialization before processing chat requests. This involves loading the specified LLM, configuring WebGPU resources, and preparing the inference engine.

```mermaid
sequenceDiagram
    participant Chat as "Chat Component"
    participant Store as "useChatStore"
    participant WebLLMApi as "WebLLMApi"
    participant Worker as "Worker (Service/Web)"
    participant WebGPU as "WebGPU"
    
    Chat->>Store: onUserInput(content, llm, images?)
    Store->>WebLLMApi: chat(options)
    
    alt Not initialized or config changed
        WebLLMApi->>WebLLMApi: isDifferentConfig()
        WebLLMApi->>WebLLMApi: initModel()
        WebLLMApi->>Worker: setInitProgressCallback()
        WebLLMApi->>Worker: reload(model, config)
        Worker->>WebGPU: Initialize resources
        Worker->>WebLLMApi: Progress updates
        WebLLMApi->>Store: Progress callbacks
    end
    
    WebLLMApi->>Worker: chatCompletion(messages)
    Worker->>WebGPU: Process inference
    
    loop For each token
        Worker->>WebLLMApi: Stream token
        WebLLMApi->>Store: onUpdate callback
    end
    
    Worker->>WebLLMApi: Complete response
    WebLLMApi->>Store: onFinish callback
```

Sources: [app/client/webllm.ts:73-98](), [app/store/chat.ts:283-387]()

## 4. Chat Processing

The WebLLM Client processes chat requests through a series of steps:

1. Initialization check and model loading (if necessary)
2. Message formatting and submission
3. Token-by-token response streaming (if enabled)
4. Completion and error handling

### 4.1 Chat Method Implementation

The `chat` method is the primary entry point for chat interactions:

```mermaid
flowchart TD
    Start["chat(options)"] --> InitCheck["Check initialization"]
    
    InitCheck --> IsInitialized{"Is initialized and\nsame config?"}
    IsInitialized -->|"No"| InitModel["Initialize model"]
    InitModel --> HandleInitError{"Error during\ninitialization?"}
    HandleInitError -->|"Yes"| ReportError["Report error"]
    HandleInitError -->|"No"| ChatCompletion
    
    IsInitialized -->|"Yes"| ChatCompletion["Process chat completion"]
    
    ChatCompletion --> IsStream{"Stream enabled?"}
    IsStream -->|"Yes"| StreamProcess["Process streaming response"]
    IsStream -->|"No"| SingleResponse["Process single response"]
    
    StreamProcess --> AppendTokens["Append tokens and update UI"]
    AppendTokens --> StreamComplete{"Stream complete?"}
    StreamComplete -->|"No"| AppendTokens
    StreamComplete -->|"Yes"| FinishResponse
    
    SingleResponse --> FinishResponse["Call onFinish callback"]
    
    FinishResponse --> End["End"]
    ReportError --> End
```

Sources: [app/client/webllm.ts:84-139]()

### 4.2 Chat Completion Process

The `chatCompletion` method handles the actual interaction with the model:

```mermaid
flowchart TD
    Start["chatCompletion(stream, messages, onUpdate)"] --> CallEngine["Call engine.chatCompletion()"]
    
    CallEngine --> IsStream{"Stream enabled?"}
    
    IsStream -->|"Yes"| ProcessStream["Process AsyncIterable"]
    ProcessStream --> IterateChunks["Iterate through chunks"]
    IterateChunks --> HasContent{"Chunk has content?"}
    HasContent -->|"Yes"| AppendContent["Append content"]
    HasContent -->|"No"| CheckUsage
    AppendContent --> CallUpdate["Call onUpdate callback"]
    CallUpdate --> CheckUsage
    
    CheckUsage{"Chunk has usage info?"} -->|"Yes"| StoreUsage["Store usage info"]
    CheckUsage -->|"No"| CheckFinishReason
    StoreUsage --> CheckFinishReason
    
    CheckFinishReason{"Has finish reason?"} -->|"Yes"| StoreReason["Store finish reason"]
    CheckFinishReason -->|"No"| MoreChunks
    StoreReason --> MoreChunks
    
    MoreChunks{"More chunks?"} -->|"Yes"| IterateChunks
    MoreChunks -->|"No"| ReturnStreaming["Return content, stopReason, usage"]
    
    IsStream -->|"No"| ProcessSingle["Process single response"]
    ProcessSingle --> ReturnSingle["Return message content, finish reason, usage"]
    
    ReturnStreaming --> End["End"]
    ReturnSingle --> End
```

Sources: [app/client/webllm.ts:178-223]()

## 5. Integration with Chat System

The WebLLM Client integrates with the chat system through the `useChatStore`, which manages chat sessions, messages, and interactions with LLM clients.

### 5.1 Message Flow

When a user sends a message, it follows this path through the WebLLM Client:

```mermaid
graph TD
    subgraph "User Interface"
        InputPanel["Input Panel"] --> ChatStore["useChatStore.onUserInput()"]
    end
    
    subgraph "State Management"
        ChatStore --> CreateMessage["Create user message and bot message"]
        CreateMessage --> GetContextMessages["Get messages with memory"]
        GetContextMessages --> UpdateSession["Update session with messages"]
    end
    
    subgraph "WebLLM Client"
        UpdateSession --> WebLLMChat["WebLLMApi.chat()"]
        WebLLMChat --> InitModel["Initialize model if needed"]
        InitModel --> RequestChat["Perform chat completion"]
        RequestChat --> StreamResponse["Stream response tokens"]
    end
    
    subgraph "Chat UI Updates"
        StreamResponse --> UpdateUI["Update UI via callbacks"]
        UpdateUI --> OnFinish["Execute onFinish when complete"]
        OnFinish --> UpdateStats["Update chat statistics"]
        UpdateStats --> Summarize["Optionally summarize chat"]
    end
```

Sources: [app/store/chat.ts:283-387](), [app/client/webllm.ts:84-139]()

### 5.2 Callback Handling

The WebLLM Client uses a callback-based system to handle streaming responses and updates:

| Callback | Description | Caller | Handler |
|----------|-------------|--------|---------|
| `onUpdate` | Called for each token in streaming responses | `WebLLMApi.chatCompletion` | `useChatStore` UI update |
| `onFinish` | Called when response is complete | `WebLLMApi.chat` | `useChatStore` message finalization |
| `onError` | Called when an error occurs | `WebLLMApi.chat` | `useChatStore` error display |

Sources: [app/client/webllm.ts:84-139](), [app/client/api.ts:38-49]()

## 6. Error Handling

The WebLLM Client implements robust error handling for various scenarios:

1. **Initialization Errors**: Captures and reports errors during model loading and initialization
2. **WebGPU Compatibility Errors**: Special handling for WebGPU-related errors with helpful links
3. **Communication Errors**: Handles errors in worker communication
4. **Empty Response Handling**: Reports when the LLM generates an empty response

For browser compatibility errors, the client enhances error messages with additional context, such as adding a link to the WebGPU compatibility chart.

Sources: [app/client/webllm.ts:89-97](), [app/client/webllm.ts:112-138]()

## 7. Worker Implementation Details

### 7.1 Service Worker

The Service Worker implementation provides persistent background execution for the WebLLM engine:

```mermaid
flowchart TD
    SW["Service Worker"] --> Activate["activate event"]
    SW --> Install["install event"]
    SW --> Message["message event"]
    
    Activate --> CreateHandler["Create ServiceWorkerMLCEngineHandler"]
    Install --> SkipWaiting["skipWaiting()"]
    Install --> CacheOpen["Open cache storage"]
    
    Message --> CheckHandler{"Handler exists?"}
    CheckHandler -->|"No"| CreateNewHandler["Create new handler"]
    CheckHandler -->|"Yes"| HandleMessage["Handle message"]
    
    HandleMessage --> CheckGPU{"Check WebGPU\navailability?"}
    CheckGPU -->|"Yes"| PerformCheck["Check GPU adapter"]
    PerformCheck --> SendReply["Send reply to client"]
```

Sources: [app/worker/service-worker.ts:1-63]()

### 7.2 Web Worker

The Web Worker implementation provides dedicated threading for model inference:

```mermaid
flowchart TD
    WW["Web Worker"] --> OnMessage["onmessage event"]
    
    OnMessage --> CheckHandler{"Handler exists?"}
    CheckHandler -->|"No"| CreateHandler["Create WebWorkerMLCEngineHandler"]
    CheckHandler -->|"Yes"| HandleMessage["Handle message via handler"]
```

Sources: [app/worker/web-worker.ts:1-14]()

## 8. Performance Considerations

Using WebLLM Client for in-browser inference has several performance implications:

1. **GPU Requirements**: Requires WebGPU support and sufficient GPU memory
2. **Initial Loading**: First-time model loading may take significant time
3. **Caching**: Supports IndexedDB caching for faster subsequent loads
4. **Keep-Alive**: Implements a keep-alive mechanism for service workers to prevent premature termination

The WebLLM Client automatically handles these considerations, including implementing a 5-second keep-alive interval for service workers.

Sources: [app/client/webllm.ts:22-22](), [app/client/webllm.ts:45-49]()

## 9. Integration Example

Below is a simplified example of how the chat store integrates with the WebLLM Client:

```mermaid
sequenceDiagram
    participant User
    participant ChatStore as "useChatStore"
    participant WebLLMClient as "WebLLMApi"
    participant Worker as "Worker"
    
    User->>ChatStore: Send message "Hello, WebLLM!"
    ChatStore->>ChatStore: Create user and bot messages
    ChatStore->>ChatStore: Prepare context with memory
    ChatStore->>WebLLMClient: chat(messages, config)
    
    WebLLMClient->>WebLLMClient: Check initialization
    WebLLMClient->>Worker: Request chat completion
    
    loop For each token
        Worker-->>WebLLMClient: Stream token "Hello"
        WebLLMClient-->>ChatStore: onUpdate("Hello")
        ChatStore-->>User: Update UI with "Hello"
        
        Worker-->>WebLLMClient: Stream token ", how"
        WebLLMClient-->>ChatStore: onUpdate("Hello, how")
        ChatStore-->>User: Update UI with "Hello, how"
        
        Worker-->>WebLLMClient: Stream token " can I help"
        WebLLMClient-->>ChatStore: onUpdate("Hello, how can I help")
        ChatStore-->>User: Update UI with "Hello, how can I help"
    end
    
    Worker-->>WebLLMClient: Complete with usage stats
    WebLLMClient-->>ChatStore: onFinish with final message
    ChatStore-->>User: Display complete message
    ChatStore->>ChatStore: Update statistics and summarize
```

Sources: [app/store/chat.ts:283-387](), [app/client/webllm.ts:84-139](), [app/client/webllm.ts:178-223]()

---

# Page: MLC-LLM API Client

# MLC-LLM API Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/client/api.ts](app/client/api.ts)
- [app/client/mlcllm.ts](app/client/mlcllm.ts)
- [app/client/webllm.ts](app/client/webllm.ts)
- [app/store/chat.ts](app/store/chat.ts)
- [app/worker/service-worker.ts](app/worker/service-worker.ts)
- [app/worker/web-worker.ts](app/worker/web-worker.ts)

</details>



This document provides technical documentation for the MLC-LLM API Client, a component of WebLLM Chat that enables the application to connect to remote MLC-LLM API endpoints for language model inference. For information about local in-browser model inference, see [WebLLM Client](#5.1).

## Overview

The MLC-LLM API Client allows the WebLLM Chat application to communicate with remote MLC-LLM API servers instead of running models directly in the browser. This provides flexibility for users who may want to leverage more powerful remote computing resources or models that are too large to run efficiently in the browser.

```mermaid
graph TD
    subgraph "WebLLM Chat System"
        UI["Chat UI"]
        Store["useChatStore"]
        Client["LLM Client"]
        
        UI <--> Store
        Store -- "sends requests" --> Client
        Client -- "streaming responses" --> Store
    end
    
    subgraph "Client Types"
        Client --> WebLLM["WebLLM Client"]
        Client --> MLCLLM["MLC-LLM API Client"]
    end
    
    WebLLM -- "WebGPU" --> LocalInference["Local Inference"]
    MLCLLM -- "HTTP/REST" --> RemoteEndpoint["Remote MLC-LLM API Server"]
```

Sources: [app/client/mlcllm.ts:9-117](), [app/client/api.ts:72-76]()

## Architecture

The MLC-LLM API Client implements the common `LLMApi` interface which is also implemented by the WebLLM Client. This allows the application to switch between local and remote inference seamlessly.

```mermaid
classDiagram
    class LLMApi {
        <<abstract>>
        +chat(options: ChatOptions): Promise~void~
        +abort(): Promise~void~
        +models(): Promise~ModelRecord[]|Model[]~
    }
    
    class MlcLLMApi {
        -endpoint: string
        -abortController: AbortController|null
        +constructor(endpoint: string)
        +chat(options: ChatOptions): Promise~void~
        +abort(): Promise~void~
        +models(): Promise~Model[]~
    }
    
    class WebLLMApi {
        -llmConfig: LLMConfig
        -initialized: boolean
        -webllm: WebLLMHandler
        +constructor(type: string, logLevel: LogLevel)
        +chat(options: ChatOptions): Promise~void~
        +abort(): Promise~void~
        +models(): Promise~ModelRecord[]~
    }
    
    LLMApi <|-- MlcLLMApi
    LLMApi <|-- WebLLMApi
```

Sources: [app/client/mlcllm.ts:9-117](), [app/client/api.ts:72-76](), [app/client/webllm.ts:36-224]()

## Core Components

### MlcLLMApi Class

The `MlcLLMApi` class is the main implementation of the MLC-LLM API Client. It handles communication with the remote MLC-LLM API server through HTTP requests.

Key components:
- **Constructor**: Initializes with the remote API endpoint URL
- **chat**: Sends chat completion requests and handles streaming/non-streaming responses
- **abort**: Cancels in-progress requests using AbortController
- **models**: Retrieves available models from the API server

Sources: [app/client/mlcllm.ts:9-117]()

### Request Flow

```mermaid
sequenceDiagram
    participant App as "Chat Application"
    participant Client as "MlcLLMApi"
    participant Server as "Remote MLC-LLM API Server"
    
    App->>Client: chat(options)
    Note over Client: Create payload with messages and config
    Client->>Client: this.abortController = new AbortController()
    Client->>Server: POST /v1/chat/completions
    
    alt stream=true
        loop Until stream ends
            Server-->>Client: Chunk of response
            Client-->>App: options.onUpdate(reply, chunk)
        end
        Client-->>App: options.onFinish(reply, stopReason, usage)
    else stream=false
        Server-->>Client: Complete response
        Client-->>App: options.onFinish(message, finishReason, usage)
    end
    
    opt Error occurs
        Client-->>App: options.onError(error)
    end
```

Sources: [app/client/mlcllm.ts:17-96]()

## API Integration

The MLC-LLM API Client follows the OpenAI Chat Completions API format for compatibility:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/v1/chat/completions` | POST | Generate chat completions |
| `/v1/models` | GET | List available models |

### Chat Request Format

```
{
  "messages": [
    { "role": "system", "content": "..." },
    { "role": "user", "content": "..." },
    ...
  ],
  "model": "model-name",
  "temperature": 0.7,
  "stream": true,
  ...other parameters
}
```

Sources: [app/client/mlcllm.ts:20-23](), [app/client/api.ts:10-25](), [app/client/api.ts:27-36]()

### Response Handling

For streaming responses, the client:
1. Gets a reader from the response body
2. Reads chunks and decodes them
3. Extracts data from the chunk format `data: {...}`
4. Parses the JSON and extracts content, finish reason, and usage information
5. Calls `onUpdate` callback with partial content
6. Calls `onFinish` callback when stream ends

For non-streaming responses, the client:
1. Parses the complete JSON response
2. Calls `onFinish` with the complete message

Sources: [app/client/mlcllm.ts:43-87]()

## Integration with Chat System

The MLC-LLM API Client is integrated with the chat system through the `useChatStore`. When a user sends a message, the store calls the client's `chat` method and handles the streaming responses.

```mermaid
sequenceDiagram
    participant User
    participant UI as "Chat UI"
    participant Store as "useChatStore"
    participant Client as "MlcLLMApi"
    participant Server as "Remote MLC-LLM API"
    
    User->>UI: Enter message
    UI->>Store: onUserInput(content, llm, images?)
    Store->>Store: Create user message
    Store->>Store: Create initial bot message
    Store->>Store: getMessagesWithMemory()
    Store->>Client: chat(messages, config)
    Client->>Server: POST /v1/chat/completions
    
    loop For each chunk
        Server-->>Client: Stream response chunk
        Client-->>Store: onUpdate(reply, chunk)
        Store-->>UI: Update bot message
    end
    
    Server-->>Client: End of stream
    Client-->>Store: onFinish(reply, stopReason, usage)
    Store->>Store: Update message statistics
    Store->>Store: Summarize if needed
    Store-->>UI: Display final message
```

Sources: [app/store/chat.ts:283-388]()

## Error Handling

The MLC-LLM API Client implements comprehensive error handling:

1. **Network Errors**: Caught in the try-catch block around the fetch request
2. **Aborted Requests**: Distinguished from other errors by checking for `error.name === "AbortError"`
3. **Parsing Errors**: Handled when parsing streaming response chunks
4. **API Errors**: Propagated to the application through the `onError` callback

The client provides the ability to cancel in-progress requests through the `abort()` method, which uses the AbortController API.

Sources: [app/client/mlcllm.ts:88-95](), [app/client/mlcllm.ts:99-101]()

## Model Discovery

The `models()` method fetches available models from the server:

```javascript
async models() {
  const response = await fetch(`${this.endpoint}/v1/models`);
  const jsonRes = await response.json();
  return jsonRes.data.map((model) => ({
    name: model.id,
    display_name: model.id.split("/")[model.id.split("/").length - 1],
  }));
}
```

This allows the application to dynamically discover what models are available on the remote server.

Sources: [app/client/mlcllm.ts:103-116]()

## Usage Examples

To use the MLC-LLM API Client, you need to:

1. Instantiate the client with the endpoint URL
2. Call the `chat` method with messages and configuration
3. Provide callbacks to handle updates, completion, and errors

```javascript
const client = new MlcLLMApi("https://example.com/api");
client.chat({
  messages: [
    { role: "user", content: "Hello, how are you?" }
  ],
  config: {
    model: "llama-2-7b",
    temperature: 0.7,
    stream: true,
    cache: "none"
  },
  onUpdate: (message, chunk) => {
    // Handle partial response
  },
  onFinish: (message, stopReason, usage) => {
    // Handle complete response
  },
  onError: (error) => {
    // Handle errors
  }
});
```

Sources: [app/client/mlcllm.ts:17-96](), [app/client/api.ts:38-49]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/locales/ar.ts](app/locales/ar.ts)
- [app/locales/bn.ts](app/locales/bn.ts)
- [app/locales/cn.ts](app/locales/cn.ts)
- [app/locales/cs.ts](app/locales/cs.ts)
- [app/locales/de.ts](app/locales/de.ts)
- [app/locales/en.ts](app/locales/en.ts)
- [app/locales/es.ts](app/locales/es.ts)
- [app/locales/id.ts](app/locales/id.ts)
- [app/locales/it.ts](app/locales/it.ts)
- [app/locales/jp.ts](app/locales/jp.ts)
- [app/locales/pt.ts](app/locales/pt.ts)
- [app/locales/ru.ts](app/locales/ru.ts)
- [app/locales/sk.ts](app/locales/sk.ts)
- [app/locales/tr.ts](app/locales/tr.ts)
- [app/locales/tw.ts](app/locales/tw.ts)
- [app/locales/vi.ts](app/locales/vi.ts)

</details>



This document explains the internationalization (i18n) system in the WebLLM Chat application. It covers how the application supports multiple languages through structured translation files, and provides guidance on implementing new translations.

## Architecture

The internationalization system is built around locale files in the `app/locales` directory. Each supported language has its own file containing translations for all UI text in the application.

```mermaid
graph TD
    subgraph "Locale Files"
        EN["en.ts (Base English)"]
        CN["cn.ts (Chinese)"]
        JP["jp.ts (Japanese)"]
        Other["Other Languages..."]
    end

    subgraph "Type System"
        LocaleType["LocaleType<br>Complete Type Definition"]
        PartialLocaleType["PartialLocaleType<br>Allows Partial Implementations"]
    end

    EN --> LocaleType
    LocaleType --> PartialLocaleType
    CN & JP & Other --> PartialLocaleType
```

The English locale file (`en.ts`) serves as the base definition, while other language files can provide complete or partial translations. The type system ensures consistency while allowing flexibility.

Sources: [app/locales/en.ts:1-399]()

## Translation Structure

Each locale file exports an object containing nested properties for different parts of the UI. The translations are organized hierarchically to maintain clarity and structure.

```mermaid
graph TD
    Root["Translation Object"] --> Title["Title"]
    Root --> Subtitle["Subtitle"]
    Root --> Chat["Chat"]
    Root --> Export["Export"]
    Root --> Settings["Settings"]
    Root --> Store["Store"]
    Root --> UI["UI"]
    
    Chat --> ChatSubTitle["SubTitle"]
    Chat --> ChatActions["Actions"]
    Chat --> ChatCommands["Commands"]
    Chat --> ChatInputActions["InputActions"]
    
    Settings --> SettingsTitle["Title"]
    Settings --> SettingsLang["Lang"]
    Settings --> SettingsTheme["Theme"]
    Settings --> SettingsModel["Model"]
```

Here's a simplified example from the English locale file:

```typescript
const en = {
  Title: "WebLLM Chat",
  Subtitle: "AI Models Running in Browser",
  Chat: {
    SubTitle: (count: number) => `${count} messages`,
    Actions: {
      ChatList: "Go To Chat List",
      Export: "Export All Messages as Markdown",
      // ...more actions
    },
    // ...more chat-related translations
  },
  // ...more sections
};

export default en;
```

Sources: [app/locales/en.ts:5-387]()

## Type System

The internationalization system uses TypeScript to ensure type safety and consistency:

```typescript
type DeepPartial<T> = T extends object
  ? {
      [P in keyof T]?: DeepPartial<T[P]>;
    }
  : T;

export type LocaleType = typeof en;
export type PartialLocaleType = DeepPartial<typeof en>;
```

These type definitions allow:

- `LocaleType`: The complete type definition based on the English translations
- `PartialLocaleType`: A flexible type that allows other languages to implement only a subset of translations

This type system ensures that new language implementations maintain structural compatibility while providing the flexibility to implement translations gradually.

Sources: [app/locales/en.ts:391-398](), [app/locales/tw.ts:377-384]()

## Dynamic Translations

Many translations require dynamic content that varies at runtime. The system supports this through function-based translations:

### Simple Parameter Substitution
```typescript
ChatItemCount: (count: number) => `${count} messages`,
```

### Conditional Content
```typescript
Input: (submitKey: string) => {
  var inputHints = `${submitKey} to send`;
  if (submitKey === String(SubmitKey.Enter)) {
    inputHints += ", Shift + Enter to wrap";
  }
  return inputHints + ", / to search prompts, : to use commands";
},
```

### Multiple Parameters
```typescript
ListCount: (builtin: number, custom: number) =>
  `${builtin} built-in, ${custom} user-defined`,
```

These dynamic translations allow UI text to adapt based on application state, user preferences, or data quantities.

Sources: [app/locales/en.ts:10-67](), [app/locales/en.ts:187-188]()

## Supported Languages

The application currently supports the following languages:

| Language | File Path |
|---|---|
| English | app/locales/en.ts |
| Chinese (Simplified) | app/locales/cn.ts |
| Chinese (Traditional) | app/locales/tw.ts |
| Japanese | app/locales/jp.ts |
| German | app/locales/de.ts |
| Spanish | app/locales/es.ts |
| Italian | app/locales/it.ts |
| Turkish | app/locales/tr.ts |
| Czech | app/locales/cs.ts |
| Slovak | app/locales/sk.ts |
| Indonesian | app/locales/id.ts |
| Arabic | app/locales/ar.ts |
| Bengali | app/locales/bn.ts |
| Russian | app/locales/ru.ts |
| Vietnamese | app/locales/vi.ts |
| Portuguese | app/locales/pt.ts |

Sources: All locale files listed in the table

## Adding a New Language

To add a new language:

1. Create a new file in the `app/locales` directory (e.g., `fr.ts` for French)
2. Import the required dependencies
3. Define your translations using the `PartialLocaleType`
4. Export the translations as the default export

```typescript
import { SubmitKey } from "../store/config";
import type { PartialLocaleType } from "./index";

const fr: PartialLocaleType = {
  Title: "WebLLM Chat", // Translated title
  Chat: {
    SubTitle: (count: number) => `${count} messages`, // Translated with count
    // ...more translations
  },
  // ...more sections
};

export default fr;
```

### Important Translation Notes

- The `Lang.Name` property should remain as `"Language"` in all translations as specified in the comments:

```typescript
Lang: {
  Name: "Language", // ATTENTION: if you wanna add a new translation, please do not translate this value, leave it as `Language`
  All: "All Languages", // Translate this normally
},
```

- Pay special attention to dynamic content functions, ensuring they properly handle parameters according to the grammar and syntax of your target language
- Maintain the same property structure as the original English file for compatibility

Sources: [app/locales/en.ts:138-140](), [app/locales/cn.ts:131-134](), [app/locales/es.ts:2-4]()

## Conclusion

This internationalization system provides a flexible framework for supporting multiple languages in the WebLLM Chat application. By using a type-safe approach with partial implementations, the system allows for gradual translation of the interface while maintaining compatibility across all supported languages.

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy_preview.yml](.github/workflows/deploy_preview.yml)
- [.github/workflows/remove_deploy_preview.yml](.github/workflows/remove_deploy_preview.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [app/config/build.ts](app/config/build.ts)
- [app/config/client.ts](app/config/client.ts)
- [app/layout.tsx](app/layout.tsx)
- [next.config.mjs](next.config.mjs)
- [public/prompts.json](public/prompts.json)
- [scripts/delete-deployment-preview.sh](scripts/delete-deployment-preview.sh)
- [scripts/fetch-prompts.mjs](scripts/fetch-prompts.mjs)
- [tsconfig.json](tsconfig.json)

</details>



This document covers the deployment options and configurations for WebLLM Chat. It explains how to deploy the application in various environments, including static hosting, Docker containers, and cloud platforms like Vercel.

## 1. Deployment Options

WebLLM Chat supports multiple deployment methods to accommodate different hosting environments and use cases.

### Deployment Methods Overview

```mermaid
graph TD
    subgraph "WebLLM Chat Deployment Options"
        BuildProcess["Build Process"]
        
        subgraph "Build Modes"
            ExportMode["Static Export"]
            StandaloneMode["Server-side Rendering"]
        end
        
        subgraph "Deployment Targets"
            StaticHosting["Static Hosting<br/>(GitHub Pages, Netlify, etc)"]
            Docker["Docker Container"]
            Vercel["Vercel Platform"]
            CustomServer["Custom Node.js Server"]
        end
        
        BuildProcess --> ExportMode
        BuildProcess --> StandaloneMode
        
        ExportMode --> StaticHosting
        StandaloneMode --> Docker
        StandaloneMode --> Vercel
        StandaloneMode --> CustomServer
    end
```

Sources: [next.config.mjs:1-55](), [Dockerfile:1-54]()

### 1.1 Build Modes

WebLLM Chat supports two primary build modes configured through the `BUILD_MODE` environment variable:

| Mode | Description | Use Case |
|------|-------------|----------|
| `export` (default) | Generates static HTML/CSS/JS files | Static hosting without server-side rendering |
| `standalone` | Creates a standalone Next.js application | Docker deployments or server environments |

The build mode is configured in `next.config.mjs` and determines the output format of the application:

```javascript
const mode = process.env.BUILD_MODE ?? "export";
```

Sources: [next.config.mjs:3-4]()

## 2. Static Deployment

Static deployment is the simplest method and works well for most use cases since WebLLM Chat is designed to run primarily in the browser.

### 2.1 Building for Static Deployment

To build the application for static deployment:

1. Ensure `BUILD_MODE` is set to `export` (default)
2. Run the build command:
   ```bash
   npm run build
   ```
3. The static files will be generated in the `out` directory

### 2.2 Configuration for Static Hosting

Static deployments automatically include client-side configuration via metadata tags in the HTML:

```mermaid
graph TD
    BuildConfig["getBuildConfig()<br/>app/config/build.ts"]
    ClientConfig["getClientConfig()<br/>app/config/client.ts"]
    MetaTag["<meta name='config'>"]
    Layout["app/layout.tsx"]
    
    BuildConfig --> ClientConfig
    ClientConfig --> |"Server-side"| Layout
    Layout --> |"Embeds in"| MetaTag
    MetaTag --> |"Client reads at runtime"| ClientJS["Client JavaScript"]
```

Sources: [app/config/build.ts:1-41](), [app/config/client.ts:1-27](), [app/layout.tsx:53-55]()

## 3. Docker Deployment

WebLLM Chat can be deployed as a Docker container, which is useful for environments that require containerization.

### 3.1 Docker Container Architecture

```mermaid
graph TD
    subgraph "Docker Container"
        Entry["Container Entrypoint"]
        NextServer["Next.js Server"]
        ProxyChains["ProxyChains (Optional)"]
        
        Entry --> |"Check PROXY_URL"| ProxyDecision{"Proxy Enabled?"}
        ProxyDecision -->|"Yes"| ProxyChains --> NextServer
        ProxyDecision -->|"No"| NextServer
    end
    
    User["Browser"] --> |"HTTP Request"| Port3000["Container Port 3000"]
    Port3000 --> Entry
    
    ExternalAPI["External APIs"] <--> NextServer
```

Sources: [Dockerfile:1-54]()

### 3.2 Building and Running the Docker Container

To build and run the Docker container:

```bash
# Build the image
docker build -t webllm-chat .

# Run the container
docker run -p 3000:3000 webllm-chat
```

### 3.3 Proxy Configuration

The Docker container includes built-in proxy support via ProxyChains, which can be configured using the `PROXY_URL` environment variable:

```bash
docker run -p 3000:3000 -e PROXY_URL="http://proxy-host:port" webllm-chat
```

Sources: [Dockerfile:35-54]()

## 4. Vercel Deployment

WebLLM Chat is optimized for deployment on Vercel, with integrated CI/CD workflows for automatic deployments.

### 4.1 Vercel Deployment Flow

```mermaid
graph TD
    GithubRepo["GitHub Repository"]
    PRCreation["Pull Request Created/Updated"]
    GHActions["GitHub Actions Workflow"]
    VercelPreview["Vercel Preview Deployment"]
    PRClosed["Pull Request Closed"]
    RemovePreview["Remove Preview Deployment"]
    
    GithubRepo --> PRCreation
    PRCreation --> GHActions
    GHActions --> VercelPreview
    
    GithubRepo --> PRClosed
    PRClosed --> RemovePreview
```

Sources: [.github/workflows/deploy_preview.yml:1-21](), [.github/workflows/remove_deploy_preview.yml:1-41]()

### 4.2 Vercel Configuration

To deploy on Vercel, you need to set the following environment secrets in your GitHub repository:

| Secret | Description |
|--------|-------------|
| `VERCEL_TOKEN` | Your Vercel authentication token |
| `VERCEL_ORG_ID` | Your Vercel organization ID |
| `VERCEL_PROJECT_ID` | Your Vercel project ID |

Sources: [.github/workflows/deploy_preview.yml:2-4]()

## 5. Content Security Policy

WebLLM Chat implements a strict Content Security Policy (CSP) to enhance security. The CSP is defined in both `app/layout.tsx` and `next.config.mjs`.

```javascript
const cspHeader = `
    default-src 'self';
    script-src 'self' 'unsafe-eval' 'unsafe-inline';
    worker-src 'self';
    connect-src 'self' blob: data: https: http:;
    style-src 'self' 'unsafe-inline';
    img-src 'self' blob: data: https:;
    font-src 'self';
    object-src 'none';
    base-uri 'self';
    form-action 'self';
    frame-ancestors 'none';
    upgrade-insecure-requests;
`;
```

For non-static deployments, the CSP headers are added via Next.js middleware. For static deployments, the CSP is included inline in the HTML.

Sources: [app/layout.tsx:27-40](), [next.config.mjs:9-22]()

## 6. Environment Variables

WebLLM Chat can be configured using the following environment variables:

| Variable | Purpose | Default | Usage |
|----------|---------|---------|-------|
| `BUILD_MODE` | Determines the build output mode | `"export"` | `"export"` for static files, `"standalone"` for server |
| `DISABLE_CHUNK` | Disables code chunking for exports | `false` | Set to `true` to disable code chunking |
| `PROXY_URL` | URL for proxy configuration in Docker | - | Format: `protocol://host:port` |

Sources: [next.config.mjs:3-7](), [Dockerfile:35-54]()

## 7. Service Worker Configuration

WebLLM Chat uses service workers (via Serwist, a Workbox fork) for offline capabilities and caching. Service worker configuration is managed in `next.config.mjs` using the `withSerwistInit` function:

```javascript
export default withSerwistInit({
  swSrc: "app/worker/service-worker.ts",
  swDest: "public/sw.js",
})(nextConfig);
```

The service worker is automatically registered during deployment and handles caching of static assets and API responses.

Sources: [next.config.mjs:98-101]()

## 8. Build Information

The application captures and provides build information at runtime, including:

- Version number
- Commit hash and date
- Build mode

This information is captured in `app/config/build.ts` and made available to the client via a metadata tag in `app/layout.tsx`.

Sources: [app/config/build.ts:1-41](), [app/layout.tsx:53-55]()

## Summary

WebLLM Chat offers flexible deployment options ranging from simple static hosting to containerized deployments, with built-in support for Vercel's platform. The key to choosing the right deployment method depends on your specific requirements:

- For simplest deployment with no server: use static export
- For containerized environments: use Docker
- For CI/CD with preview deployments: use Vercel
- For custom server environments: use standalone mode

Each deployment method preserves the core functionality of running LLMs in the browser while providing different trade-offs in terms of hosting requirements and server-side capabilities.

---

# Page: Cloud Synchronization

# Cloud Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/utils/cors.ts](app/utils/cors.ts)

</details>



This document covers the Cloud Synchronization capabilities in WebLLM Chat, which enable data backup and synchronization with external services.

## Purpose and Scope

Cloud Synchronization in WebLLM Chat allows users to preserve their data beyond local browser storage. While WebLLM Chat primarily operates as a privacy-focused application that runs models directly in the browser, cloud synchronization provides options for:

- Backing up chat conversations to cloud storage
- Synchronizing data across multiple devices
- Preserving chat history and application settings

This document focuses on the foundation for cloud service communication observed in the codebase.

For more information about local storage and state management, see [State Management](#2.2).

## CORS Utility for API Communication

A fundamental component for cloud service integration is proper handling of Cross-Origin Resource Sharing (CORS) for API requests. WebLLM Chat includes a utility function specifically for this purpose.

### The corsPath Function

The `corsPath` function in [app/utils/cors.ts:1-16]() handles URL path formatting for API requests:

```mermaid
graph TD
    subgraph "corsPath Function"
        Input["Input: path string"] --> EmptyCheck{"baseUrl and path empty?"}
        EmptyCheck -- "Yes" --> ReturnEmpty["Return empty string"]
        EmptyCheck -- "No" --> LeadingSlashCheck{"Path has leading slash?"}
        LeadingSlashCheck -- "No" --> AddLeadingSlash["Add leading slash"]
        LeadingSlashCheck -- "Yes" --> SkipLeadingSlash["Skip addition"]
        AddLeadingSlash --> TrailingSlashCheck{"Path has trailing slash?"}
        SkipLeadingSlash --> TrailingSlashCheck
        TrailingSlashCheck -- "No" --> AddTrailingSlash["Add trailing slash"]
        TrailingSlashCheck -- "Yes" --> SkipTrailingSlash["Skip addition"]
        AddTrailingSlash --> Concatenate["Concatenate with baseUrl"]
        SkipTrailingSlash --> Concatenate
        Concatenate --> ReturnResult["Return formatted path"]
    end
```

This function performs several key operations:
1. Checks if both the base URL and path are empty (lines 4-6)
2. Ensures the path has a leading slash (lines 7-9)
3. Ensures the path has a trailing slash (lines 11-13)
4. Combines the formatted path with the base URL (line 15)

By ensuring consistent path formatting, this utility helps maintain reliable communication with external cloud services.

Sources: app/utils/cors.ts

## API Path Construction

The process of constructing API paths for cloud service communication involves:

```mermaid
graph LR
    subgraph "API Path Construction"
        Endpoint["Raw Endpoint (e.g., 'sync')"] --> corsPath["corsPath Function"]
        corsPath --> FormattedPath["Formatted Path (e.g., '/sync/')"]
        FormattedPath --> CompleteURL["Complete URL"]
        CompleteURL --> APIRequest["API Request"]
    end
```

The `corsPath` function transforms potentially inconsistent input paths into properly formatted URLs, which is essential for successful API communication.

Sources: app/utils/cors.ts

## Potential Cloud Synchronization Architecture

While the complete cloud synchronization implementation details are not evident from the available code, a typical architecture might include components like these:

```mermaid
graph TD
    subgraph "WebLLM Chat Application"
        UI["User Interface"] --> Controls["Sync Controls"]
        Controls --> SyncManager["Sync Manager"]
        
        ChatStore["Chat Store"] --> SyncManager
        ConfigStore["Config Store"] --> SyncManager
        
        SyncManager --> APIClient["API Client"]
        APIClient --> PathFormatter["Path Formatter (corsPath)"]
        PathFormatter --> HTTPClient["HTTP Client"]
    end
    
    HTTPClient --> CloudServices["Cloud Services"]
```

In this architecture, the `corsPath` function serves as a component within the API client layer, ensuring proper formatting of API endpoint URLs.

Sources: app/utils/cors.ts

## Data Flow for Cloud Synchronization

The typical data flow for cloud synchronization would involve several steps:

```mermaid
sequenceDiagram
    participant User
    participant UI as User Interface
    participant Store as State Stores
    participant Sync as Sync Manager
    participant API as API Client
    participant CORS as corsPath
    participant HTTP as HTTP Client
    participant Cloud as Cloud Service
    
    User->>UI: Initiate sync
    UI->>Sync: Request sync
    Sync->>Store: Get data to sync
    Store-->>Sync: App state data
    Sync->>API: Prepare API request
    API->>CORS: Format endpoint path
    Note right of CORS: Ensures proper slashes
    CORS-->>API: Return formatted path
    API->>HTTP: Send HTTP request
    HTTP->>Cloud: Forward to cloud service
    Cloud-->>HTTP: Response
    HTTP-->>API: Forward response
    API-->>Sync: Process result
    Sync-->>UI: Update sync status
    UI-->>User: Show confirmation
```

The `corsPath` function plays a specific role in this process by ensuring that the API endpoint path is properly formatted before the HTTP request is made.

Sources: app/utils/cors.ts

## Implementation Considerations

For a complete cloud synchronization system, several key considerations would need to be addressed:

| Aspect | Considerations | Potential Implementation |
|--------|----------------|--------------------------|
| Authentication | Securing access to cloud services | OAuth, API keys, custom tokens |
| Data Format | Structure of synchronized data | JSON serialization of chat history and settings |
| Conflict Resolution | Handling sync conflicts | Timestamps, versioning, merge strategies |
| Storage Options | Where data is stored | Custom endpoints, third-party services |
| Privacy | Protecting user data | Client-side encryption, minimal data transfer |
| Offline Support | Handling no connectivity | Queue sync operations, retry mechanisms |

## Summary

The Cloud Synchronization capabilities in WebLLM Chat include utilities for handling CORS path formatting in API requests. The `corsPath` function specifically ensures proper URL formatting when communicating with external services, which is a foundational requirement for cloud synchronization features.

While the complete implementation details of the cloud synchronization system may be found in other parts of the codebase, the presence of this utility indicates that WebLLM Chat is designed with external service integration in mind, potentially enabling data backup and synchronization capabilities for users.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [public/prompts.json](public/prompts.json)
- [scripts/fetch-prompts.mjs](scripts/fetch-prompts.mjs)
- [tsconfig.json](tsconfig.json)

</details>



This guide is intended for developers who want to contribute to the WebLLM Chat project. It provides information on setting up your development environment, understanding the project architecture, and contributing effectively to the codebase. For an overview of the system functionality, see [Overview](#1).

## Environment Setup

### Prerequisites

- Node.js
- Yarn package manager
- Git

### Setting up the Development Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/mlc-ai/web-llm-chat.git
   cd web-llm-chat
   ```

2. Configure local environment variables:
   Create a `.env.local` file in the root directory.

3. Install dependencies and start the development server:
   ```bash
   yarn install
   yarn dev
   ```

The development server will run at http://localhost:3000.

Sources: [README.md:47-55]()

## Project Structure

The WebLLM Chat codebase follows a typical Next.js structure with React components and Zustand state management.

```
web-llm-chat/
├── app/                  # Next.js application code
├── components/           # React UI components
├── public/               # Static assets
│   └── prompts.json      # Prompt templates
├── scripts/              # Utility scripts
├── stores/               # Zustand state management
└── .github/              # GitHub configuration
```

### Key Components Overview

```mermaid
graph TD
    subgraph "Client-Side Architecture"
        UI["React Components"]
        Stores["Zustand Stores"]
        WebLLMClient["WebLLMClient"]
        MLCLLMClient["MLCLLMClient"]
        
        UI <--> Stores
        Stores <--> WebLLMClient
        Stores <--> MLCLLMClient
    end
    
    WebLLMClient <--> WebGPU["WebGPU"]
    MLCLLMClient <--> RemoteAPI["MLC-LLM REST API"]
    
    WebGPU --> LocalInference["Local Model Inference"]
    RemoteAPI --> RemoteInference["Remote Model Inference"]
```

Sources: [README.md:17-31]()

## State Management

WebLLM Chat uses Zustand for state management. Understanding these stores is essential for development:

```mermaid
graph TD
    subgraph "Zustand State Management"
        ChatStore["useChatStore<br/>(Chat sessions & messages)"]
        ConfigStore["useAppConfig<br/>(App & model settings)"]
        PromptStore["usePromptStore<br/>(Prompt templates)"]
        TemplateStore["useTemplateStore<br/>(Chat contexts)"]
        
        ConfigStore --> ChatStore
        PromptStore --> ChatUI["Chat Interface"]
        TemplateStore --> ChatStore
    end
    
    ChatStore --> LLMClients["LLM Clients"]
    LLMClients --> ChatStore
    
    ChatUI --> ChatStore
    ChatUI --> ConfigStore
```

These stores persist state to localStorage and provide a central source of truth for the application.

## Build and Deployment

### Local Builds

```bash
# Standard production build
yarn build

# Static site export
yarn export
```

### Docker Deployment

```bash
# Build Docker image
docker build -t webllm_chat .

# Run container
docker run -d -p 3000:3000 webllm_chat

# With proxy configuration
docker run -d -p 3000:3000 \
   -e PROXY_URL=http://localhost:7890 \
   webllm_chat
```

Sources: [README.md:57-83](), [Dockerfile:1-54]()

## Development Workflow

### Chat System Data Flow

Understanding how data flows through the application is essential for development:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Chat UI"
    participant Store as "useChatStore"
    participant Client as "LLM Client"
    participant Model as "Language Model"
    
    User->>UI: Enter message
    UI->>Store: onUserInput(message)
    Store->>Store: Create user message
    Store->>Store: Create bot message
    Store->>Store: Build context with history
    Store->>Client: Send request with context
    Client->>Model: Process request
    
    loop For each token
        Model-->>Client: Stream token
        Client-->>Store: Update via callback
        Store-->>UI: Update UI with partial response
    end
    
    Model-->>Client: Complete response
    Client-->>Store: Finalize response
    Store-->>UI: Display complete response
```

## Contributing Guidelines

### Submitting Issues

When reporting bugs:
- Use the bug report template
- Provide clear steps to reproduce
- Include environment information
- Attach screenshots if applicable

For feature requests:
- Use the feature request template
- Describe the problem and proposed solution
- Explain alternatives you've considered

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-130](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-54]()

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request
6. Address feedback from reviewers

## Common Development Tasks

### Adding a New UI Component

1. Create a new component file in the appropriate directory
2. Implement the component using React and TypeScript
3. Import and use the component where needed
4. Update state management if necessary

### Working with LLM Integration

WebLLM Chat supports two ways to integrate LLMs:

| Integration Type | Description | Use Case |
|------------------|-------------|----------|
| WebLLM Client | Runs models directly in browser using WebGPU | Privacy-focused local inference |
| MLC-LLM REST API | Connects to remote inference endpoints | Custom models, more powerful inference |

To add support for a new model:
1. For WebLLM: Ensure compatibility with the WebLLM framework
2. For MLC-LLM API: Configure the endpoint in the app settings

Sources: [README.md:33-46]()

### Updating Prompts

The system includes built-in prompts for users. To update these:

1. Modify `public/prompts.json` directly, or
2. Update and run the `scripts/fetch-prompts.mjs` script:

```bash
node scripts/fetch-prompts.mjs
```

The script fetches prompts from external sources and formats them for the application.

Sources: [scripts/fetch-prompts.mjs:1-77](), [public/prompts.json:1-1058]()

## TypeScript Configuration

The project uses TypeScript with specific configuration:

```json
{
  "compilerOptions": {
    "target": "ES2015",
    "types": ["@serwist/next/typings", "@webgpu/types"],
    "lib": ["dom", "dom.iterable", "esnext", "webworker"],
    "paths": {
      "@/*": ["./*"]
    }
  }
}
```

When developing, use the `@/*` path alias for imports to maintain consistency with the codebase.

Sources: [tsconfig.json:1-36]()

## Testing and Debugging

While not explicitly documented in the provided files, we recommend:

- Using React DevTools for component debugging
- Chrome/Firefox DevTools for WebGPU debugging
- Console logging for runtime analysis
- Testing across multiple browsers for WebGPU compatibility

## Community Resources

- WebLLM Repository: https://github.com/mlc-ai/web-llm
- Discord Community: https://discord.gg/9Xpy2HGBuD
- MLC-LLM Documentation: https://llm.mlc.ai/

Join the community to ask questions and collaborate with other developers!

Sources: [README.md:85-93]()