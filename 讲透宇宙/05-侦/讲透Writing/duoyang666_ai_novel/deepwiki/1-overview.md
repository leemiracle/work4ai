<!-- source: DeepWiki mcp.deepwiki.com · repo duoyang666/ai_novel · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md

</details>



This document provides a comprehensive introduction to the AI Novel (多样智能) system, its architecture, and core functionalities. AI Novel is a local, free AI-powered application focused on content creation, knowledge management, and AI-driven conversations.

## Introduction

AI Novel (多样智能) is an integrated application designed to leverage artificial intelligence for creative writing, knowledge organization, and interactive conversations. The system operates entirely locally, prioritizing data privacy while providing advanced AI capabilities through various AI model integrations.

Key aspects of the system include:
- Completely local operation with no server dependencies
- Free to use without subscription requirements
- Support for multiple AI platforms (both cloud-based and local)
- Specialized tools for novel writing and content creation
- Advanced knowledge management capabilities
- AI-powered group chat functionality

For installation instructions and system requirements, see [System Requirements and Installation](#1.1).

Sources: [README.md:4-8]()

## System Architecture Overview

The AI Novel system is built on a modified version of OpenWebUI with custom extensions to support specialized content creation and knowledge management capabilities.

### High-Level Architecture

```mermaid
graph TD
    A["多样智能 Main Application"] --> B["AI Content Creation"]
    A --> C["Knowledge Management"]
    A --> D["AI Group Chat"]
    A --> E["External AI Integration"]
    
    B --> B1["Novel Writing"]
    B --> B2["Creation Library"]
    B --> B3["Character Settings"]
    
    C --> C1["Knowledge Base"]
    C --> C2["Knowledge Graph"]
    C --> C3["Book Analysis Library"]
    
    D --> D1["Custom Roles"]
    D --> D2["Special Prompting"]
    D --> D3["Chat Memory"]
    
    E --> E1["OpenAI"]
    E --> E2["Google Gemini"]
    E --> E3["Local GGUF Models"]
    E --> E4["Other AI Platforms"]
```

The system is organized into four primary subsystems:
1. **AI Content Creation** - Tools for novel writing and content generation
2. **Knowledge Management** - Components for organizing and accessing information
3. **AI Group Chat** - Interactive conversation features with custom roles
4. **External AI Integration** - Connectors to various AI models and platforms

Sources: [README.md:16-46](), [README.md:153-164]()

### Core Components and Data Flow

```mermaid
flowchart TD
    User["User"] <--> UI["Modified OpenWebUI Interface"]
    UI <--> Core["Core Application Logic"]
    
    subgraph "AI Processing Layer"
        Core --> AIDispatcher["AI Dispatcher"]
        AIDispatcher --> AIAgents["AI Agents"]
        AIAgents --> AIClients["AI Platform Clients"]
        
        AIClients --> OpenAIClient["OpenAI Client"]
        AIClients --> GeminiClient["Google Gemini Client"]
        AIClients --> LocalClient["Local Models Client"]
        AIClients --> OtherClients["Other API Clients"]
    end
    
    subgraph "Data Storage Layer"
        Core --> KnowledgeBase["Knowledge Base"]
        Core --> VectorStorage["Vector Storage"]
        Core --> DocumentStorage["Document Storage"]
        Core --> SettingsStorage["Settings Storage"]
        
        KnowledgeBase --> ChunkProcessor["Text Chunk Processor"]
        VectorStorage --> Embeddings["Text Embeddings"]
    end
    
    OpenAIClient --> |"API Calls"| ExternalAPIs["External AI APIs"]
    GeminiClient --> |"API Calls"| ExternalAPIs
    OtherClients --> |"API Calls"| ExternalAPIs
    
    LocalClient --> |"Local Processing"| LocalModels["Local GGUF Models"]
```

This diagram illustrates how data flows through the system. User interactions are processed through the modified OpenWebUI interface, which communicates with the core application logic. The AI Processing Layer handles requests to various AI platforms, while the Data Storage Layer manages the system's knowledge and configuration.

Sources: [README.md:219-228](), [README.md:144-150](), [README.md:214-217]()

## Key Features

AI Novel provides several key capabilities organized by functional area:

### AI Content Creation

- **Novel Writing System**: Structured approach to novel creation including synopsis, outlines, drafts, and polishing
- **Character and Plot Development**: Tools for creating and managing character profiles and plot structures
- **Creation Library**: Storage and management of creative content with retrieval capabilities

For detailed information about content creation features, see [AI Content Creation](#2).

Sources: [README.md:17-20](), [README.md:74-84]()

### Knowledge Management

- **Knowledge Base**: System for importing, storing, and retrieving reference materials
- **Knowledge Graph**: Visual representation of relationships between knowledge entities
- **Book Analysis Library**: Tools for analyzing and extracting information from existing books
- **Text Vectorization**: Conversion of text to vector representations for semantic search

For more details on knowledge management capabilities, see [Knowledge Management](#3).

Sources: [README.md:21-23](), [README.md:153-157](), [README.md:198-207]()

### AI Group Chat

- **Custom Role Configuration**: Creation of specialized AI personalities with defined roles
- **Group Conversation**: Multiple AI characters interacting simultaneously
- **Special Prompting**: Advanced prompt engineering for specific chat behaviors

For more information about the AI chat features, see [AI Group Chat](#4).

Sources: [README.md:24-26](), [README.md:81-83]()

### External AI Integration

The system supports multiple AI platforms through a flexible integration architecture:

```mermaid
graph TD
    A["AIDispatcher"] --> B["AIAgents"]
    B --> C["AI Platform Interface Layer"]
    
    C --> |"Configurable API"| D["OpenAI"]
    C --> |"Configurable API"| E["Google Gemini"]
    C --> |"Configurable API"| F["Zhipu GLM"]
    C --> |"Configurable API"| G["Alibaba"]
    C --> |"Configurable API"| H["Baidu"]
    C --> |"Local Processing"| I["Ollama"]
    C --> |"Local Processing"| J["Local GGUF Models"]
    C --> |"Configurable API"| K["SiliconFlow"]
```

This architecture allows the system to work with different AI platforms through a standardized interface. Users can configure API keys for cloud-based services or use local models for offline operation.

For more details on AI platform integration, see [External AI Integration](#5).

Sources: [README.md:27-39](), [README.md:144-150](), [README.md:187-191]()

## Novel Creation Workflow

The novel creation process follows a structured approach:

```mermaid
flowchart TD
    A["Novel Creation Start"] --> B["Generate Synopsis"]
    B --> C["Generate Main Outline"]
    C --> D["Generate Chapter Outlines"]
    D --> E["Generate Detailed Outlines"]
    E --> F["Generate Draft Text"]
    F --> G["Refine and Polish Text"]
    
    H["Knowledge Base"] -.-> |"Reference"| C
    H -.-> |"Reference"| D
    H -.-> |"Reference"| E
    H -.-> |"Reference"| F
    
    I["Book Analysis Library"] -.-> |"Inspiration"| C
    I -.-> |"Inspiration"| D
    I -.-> |"Character References"| F
    
    J["Custom Settings"] --> K["World Settings"]
    J --> L["Character Settings"]
    
    K -.-> C
    K -.-> D
    L -.-> D
    L -.-> F
    
    M["Previous Chapters"] -.-> |"Consistency"| F
```

This workflow integrates with the knowledge base, book analysis library, and custom settings to provide references and maintain consistency throughout the creation process.

Sources: [README.md:91-92](), [README.md:67-70]()

## Technical Implementation

The system is built using a combination of components:

### Core AI Components

| Component | Purpose |
|-----------|---------|
| AiDispatcher | Routes AI requests to appropriate platforms |
| AiAgent | Manages interaction with specific AI models |
| AiAgentConfig | Configures agent parameters and behavior |
| ComAiOpenAi | Handles OpenAI API communication |
| OpenAiClient | Client implementation for OpenAI services |

Sources: [README.md:144-150]()

### Knowledge Processing Components

| Component | Purpose |
|-----------|---------|
| Vector Processing | Manages text vectorization and retrieval |
| Chroma Vector DB | Stores and searches vector embeddings |
| Book Analysis | Analyzes and extracts information from books |
| Chapter Splitting | Divides books into analyzable segments |
| LLM Analysis | Uses AI to analyze and categorize content |

The system is implemented as a desktop application with a compiled size under 100MB, achieved through AOT (Ahead-of-Time) compilation techniques.

Sources: [README.md:214-217](), [README.md:118-119](), [README.md:66-66]()

## System Evolution

AI Novel has undergone continuous development with regular updates introducing new features:

| Version Date | Key Changes |
|--------------|-------------|
| 2025-05-10 | Added guided novel creation, donation channels, favorites list |
| 2025-04-28 | Transition to fully local operation, removed server dependencies |
| 2025-04-23 | Added custom parsing, node merging, knowledge graph enhancements |
| 2025-04-12 | Added image library, enhanced book analysis capabilities |
| 2025-03-30 | Added custom prompt parsing, creative library improvements |
| 2025-03-22 | AOT compilation, improved novel creation settings |
| 2025-03-16 | Enhanced novel creation with outline generation tools |
| 2025-03-06 | Added AI group chat functionality, character generation |
| 2025-02-19 | Added semi-automated creative workflow, chapter management |

The ongoing development focuses on enhancing creative capabilities, knowledge management, and AI integration while maintaining local operation and user privacy.

Sources: [README.md:15-165]()

## Conclusion

AI Novel (多样智能) provides a comprehensive set of tools for AI-assisted content creation, knowledge management, and interactive conversations. By combining local operation with flexible AI integration, the system offers powerful capabilities while prioritizing user privacy and control.

For more specific details about the system components and features, please refer to the other sections of this wiki.

---

