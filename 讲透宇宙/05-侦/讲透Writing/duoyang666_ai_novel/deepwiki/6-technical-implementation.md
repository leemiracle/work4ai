<!-- source: DeepWiki mcp.deepwiki.com · repo duoyang666/ai_novel · page 6 Technical Implementation · fetched 2026-11-12 -->

# Technical Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- group/start.csproj

</details>



This document provides a technical overview of the AI Novel (多样智能) system architecture, implementation details, and key components. It explains how the different subsystems work together to deliver the application's functionality. For specific build and deployment information, see [Build and Deployment](#6.1).

## System Architecture Overview

The AI Novel system is built on a modular architecture with clear separation of concerns. The core application is implemented in .NET 8.0, with a modified version of OpenWebUI for the frontend interface.

```mermaid
flowchart TD
    UI["Modified OpenWebUI Interface"] <--> CoreApp["Core Application (.NET 8.0)"]
    
    CoreApp --> AIProcLayer["AI Processing Layer"]
    CoreApp --> DataLayer["Data Storage Layer"]
    CoreApp --> UICom["UI Communication Layer"]
    
    AIProcLayer --> Dispatcher["AiDispatcher"]
    Dispatcher --> Agents["AiAgent"]
    Agents --> Clients["AI Platform Clients"]
    
    Clients --> OpenAIClient["ComAiOpenAi"]
    Clients --> GeminiClient["Gemini Client"]
    Clients --> LocalClient["Local Models Client"]
    Clients --> OtherClients["Other API Clients"]
    
    DataLayer --> KnowledgeBase["Knowledge Base"]
    DataLayer --> VectorStorage["Vector Storage (Chroma)"]
    DataLayer --> DocStorage["Document Storage"]
    DataLayer --> SettingsStorage["Settings Storage"]
```

Sources: README.md, group/start.csproj

## Core Components

### AI Processing Layer

The AI Processing Layer manages communication with various AI platforms through a standardized interface. This layer contains the following key components:

```mermaid
flowchart TD
    subgraph "AI Processing Layer"
        Dispatcher["AiDispatcher"] --> |"Manages"| Agents["AiAgent"]
        Agents --> |"Configured by"| AgentConfig["AiAgentConfig"]
        Agents --> |"Uses"| Clients["AI Platform Clients"]
        
        Clients --> OpenAIImpl["ComAiOpenAi"]
        OpenAIImpl --> OpenAIClient["OpenAiClient"]
        OpenAIClient --> |"Uses"| ReqResp["OpenAIRequest/Response"]
        
        Clients --> GeminiImpl["Google Gemini Client"]
        Clients --> ZhipuImpl["Zhipu GLM Client"]
        Clients --> AlibabaImpl["Alibaba Client"]
        Clients --> BaiduImpl["Baidu Client"]
        Clients --> SiliconFlowImpl["SiliconFlow Client"]
        Clients --> OllamaImpl["Ollama Client"]
        Clients --> GGUFImpl["Local GGUF Models Client"]
    end
```

Sources: README.md

**Key Components:**

1. **AiDispatcher**: The central component that receives requests from the application and routes them to appropriate AI agents
2. **AiAgent**: Specialized components for handling specific AI tasks (novel writing, knowledge processing, etc.)
3. **AI Platform Clients**: Adapters for communicating with different AI services (OpenAI, Gemini, etc.)

### Data Storage Layer

The Data Storage Layer handles persistent data management, including knowledge bases, vector storage, and user settings.

```mermaid
flowchart TD
    subgraph "Data Storage Layer"
        KnowledgeBase["Knowledge Base"] --> |"Processes"| Chunks["Text Chunk Processor"]
        KnowledgeBase --> |"Stores"| KBData["Knowledge Data"]
        
        VectorDB["Vector Storage"] --> |"Uses"| Embeddings["M3E Embedding Model"]
        VectorDB --> |"Implements"| ChromaDB["Chroma Vector DB"]
        
        DocStorage["Document Storage"] --> |"Manages"| Files["File System"]
        Settings["Settings Storage"] --> |"Manages"| UserConfig["User Configuration"]
    end
```

Sources: README.md

**Key Components:**

1. **Knowledge Base**: Stores structured and unstructured information for AI reference
2. **Vector Storage**: Maintains vector embeddings using M3E model for semantic search
3. **Document Storage**: Manages uploaded files and generated content
4. **Settings Storage**: Maintains user preferences and AI configuration

## AI Platform Integration

The system supports multiple AI platforms through a standardized interface, allowing users to choose their preferred AI service.

| AI Platform | Integration Type | Configuration |
|-------------|------------------|--------------|
| OpenAI | API Key | Custom endpoint support with key rotation |
| Google Gemini | API Key | Supports proxy configurations |
| Zhipu GLM | API Key | Supports GLM-4, GLM-4-flash, GLM-4-long |
| Alibaba | API Key | Standard API integration |
| Baidu | API Key | Standard API integration |
| SiliconFlow | API Key | Free tier access with token limits |
| Ollama | Local | Local model server integration |
| GGUF Models | Local | Direct local model loading |

Sources: README.md

The platform integration is implemented with adapter classes that translate between the system's standardized request format and platform-specific API formats. This allows for easy switching between AI providers without affecting the rest of the application.

## Text Processing Implementation

The system employs sophisticated text processing techniques for knowledge management, vectorization, and book analysis.

```mermaid
flowchart TD
    subgraph "Text Processing System"
        TextProc["Text Processing"] --> Vectorization["Vector Processing"]
        TextProc --> BookAnalysis["Book Analysis Library"]
        TextProc --> ChunkProcessing["Text Chunk Processing"]
        
        Vectorization --> |"Uses"| M3EModel["M3E Embedding Model"]
        Vectorization --> |"Stores in"| ChromaVDB["Chroma Vector DB"]
        
        BookAnalysis --> ChapterSplit["Chapter Splitting"]
        BookAnalysis --> ContentAnalysis["Content Analysis"]
        BookAnalysis --> CharacterAnalysis["Character Analysis"]
        BookAnalysis --> PlotAnalysis["Plot Analysis"]
        
        ChunkProcessing --> ProcessDocs["Document Processing"]
        ChunkProcessing --> CreateKG["Knowledge Graph Creation"]
    end
```

Sources: README.md

**Key Components:**

1. **Vector Processing**: Converts text into vector embeddings for semantic search
2. **Book Analysis Library**: Analyzes books to extract characters, plot elements, and writing patterns
3. **Text Chunk Processing**: Breaks documents into manageable chunks for knowledge base integration

## Technical Dependencies

The system relies on several key technical dependencies to function properly:

| Dependency | Version | Purpose |
|------------|---------|---------|
| .NET | 8.0 | Core application runtime |
| Newtonsoft.Json | 13.0.3 | JSON processing and serialization |
| System.IO.Pipelines | 9.0.0 | High-performance I/O operations |
| M3E Model | - | Local text vectorization model |
| Chroma | - | Vector database for embeddings |
| Modified OpenWebUI | - | User interface framework |

Sources: group/start.csproj, README.md

## Build Process

The system uses modern build techniques to create a compact, efficient application:

```mermaid
flowchart LR
    Source["Source Code"] --> Compile[".NET Compiler"]
    Compile --> Binaries["Application Binaries"]
    Binaries --> AOT["AOT Compilation"]
    AOT --> Package["Self-contained Package (<100MB)"]
```

Sources: group/start.csproj, README.md

The build process leverages .NET 8.0's Ahead-of-Time (AOT) compilation capabilities to reduce the application size to under 100MB while maintaining performance. This makes the application easy to distribute and install.

## Data Flow Architecture

The following diagram illustrates how data flows through the system during a typical operation, such as AI-assisted novel writing:

```mermaid
sequenceDiagram
    participant User
    participant UI as Modified OpenWebUI
    participant Core as Core Application
    participant Dispatcher as AiDispatcher
    participant Agent as AiAgent
    participant AIClient as AI Platform Client
    participant KB as Knowledge Base
    participant Vector as Vector Storage
    
    User->>UI: Request (e.g., Generate Chapter)
    UI->>Core: Forward Request
    Core->>KB: Query Relevant Knowledge
    KB->>Vector: Semantic Search
    Vector-->>KB: Return Relevant Chunks
    KB-->>Core: Return Knowledge Context
    Core->>Dispatcher: Request with Context
    Dispatcher->>Agent: Route to Appropriate Agent
    Agent->>AIClient: Format Platform-Specific Request
    AIClient->>AIClient: Add API Keys & Format
    AIClient-->>Agent: Stream Response
    Agent-->>Dispatcher: Process Response
    Dispatcher-->>Core: Return Processed Result
    Core-->>UI: Return Formatted Result
    UI-->>User: Display Result
```

Sources: README.md

## Storage Architecture

The system uses a local-first storage approach to ensure privacy and offline functionality:

| Data Type | Storage Method | Format | Purpose |
|-----------|---------------|--------|---------|
| Knowledge Base | Local files | JSON/Text | Store structured knowledge |
| Vector Embeddings | Chroma DB | Binary | Semantic search capabilities |
| User Settings | Configuration files | JSON | Store user preferences |
| AI Configurations | Configuration files | JSON | Store API keys and endpoints |
| Chat History | Local files | JSON | Store conversation history |
| Novel Content | Local files | Text/JSON | Store created content |

Sources: README.md

## Summary

The AI Novel (多样智能) system employs a sophisticated technical architecture that balances flexibility, performance, and user privacy. By using a modular design with standardized interfaces, the system can support multiple AI platforms while maintaining a consistent user experience. The local-first approach to data storage ensures that user content remains private and accessible offline.

The implementation leverages modern .NET technologies like AOT compilation for a compact application size, along with specialized components for AI processing, knowledge management, and text analysis. This architecture enables the system to provide advanced AI-assisted content creation features without requiring server-side processing.

---

