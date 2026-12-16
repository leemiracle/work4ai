<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/web-llm-chat · page 2 System Architecture · fetched 2026-11-18 -->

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

