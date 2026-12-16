<!-- source: DeepWiki mcp.deepwiki.com · repo MaoXiaoYuZ/Long-Novel-GPT · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- readme.md

</details>



## Purpose and Scope

Long-Novel-GPT (LNGPT) is an advanced system designed to generate long-form novels using Large Language Models (LLMs) and Retrieval-Augmented Generation (RAG) techniques. This wiki page provides a technical overview of the system's architecture, key components, and workflows. LNGPT enables users to import existing novels, extract plot elements and character relationships, create plot outlines, generate draft content iteratively, and make targeted modifications to content based on user input.

For detailed information about the system architecture, see [Architecture](#2). For information about LLM integration, see [LLM Integration](#3).

Sources: [readme.md:17-31]()

## System Architecture Overview

LNGPT follows a modular architecture that separates concerns between frontend interfaces, backend processing, and LLM integration. The system orchestrates multiple specialized components to handle different stages of novel creation.

```mermaid
graph TD
    User["User"] -->|"Interacts with"| Frontend["Web/Gradio Frontend"]
    Frontend -->|"Sends requests"| Backend["Backend API"]
    Backend -->|"Uses"| PromptSystem["Prompt Processing System"]
    Backend -->|"Orchestrates"| NovelWriters["Novel Writers"]
    Backend -->|"Calls"| LLMAPI["LLM API Layer"]
    
    NovelWriters -->|"Uses"| PromptSystem
    NovelWriters -->|"Calls"| LLMAPI
    
    subgraph "NovelGenerationPipeline"
        OutlineWriter["Outline Writer"]
        PlotWriter["Plot Writer"]
        DraftWriter["Draft Writer"]
    end
    
    NovelWriters --> OutlineWriter
    NovelWriters --> PlotWriter
    NovelWriters --> DraftWriter
    
    subgraph "LLMProviders"
        LLMAPI --> BaiduAPI["Baidu Wenxin API"]
        LLMAPI --> OpenAIAPI["OpenAI API"]
        LLMAPI --> ZhipuAIAPI["ZhipuAI API"]
        LLMAPI --> DoubaoAPI["Doubao API"]
        LLMAPI --> LocalLLM["Local LLM Service"]
    end
```

Sources: [readme.md:19-30]()

## Key Components

The Long-Novel-GPT system consists of several core components that work together to enable long-form novel generation:

| Component | Description | Purpose |
|-----------|-------------|---------|
| Prompt Processing System | Framework for loading, formatting, and executing prompts | Manages how the system communicates with LLMs to generate content |
| Novel Writer Pipeline | Three-stage writer system (Outline, Plot, Draft) | Handles the progressive generation of novel content |
| LLM API Integration Layer | Abstraction for multiple LLM providers | Provides unified access to different LLM services |
| Frontend Interfaces | Web and Gradio-based interfaces | Enables user interaction with the system |
| Backend API | API endpoints for content generation | Orchestrates the generation process |
| Text Chunking System | Manages large texts in manageable pieces | Enables processing of long-form content within LLM context limits |

Sources: [readme.md:19-31](), [readme.md:114-146]()

## Novel Generation Workflow

Long-Novel-GPT implements a staged approach to novel generation that mirrors human writing processes:

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "Frontend (Web/Gradio)"
    participant Backend as "Backend API"
    participant OutlineWriter as "Outline Writer"
    participant PlotWriter as "Plot Writer"
    participant DraftWriter as "Draft Writer"
    participant LLM as "LLM API"
    
    User->>Frontend: Input idea/feedback
    Frontend->>Backend: Request generation
    
    rect rgb(200, 200, 200)
        note right of Backend: Stage 1: Outline Creation
        Backend->>OutlineWriter: Initialize
        OutlineWriter->>LLM: Request outline generation
        LLM-->>OutlineWriter: Return outline
        OutlineWriter-->>Backend: Return structured outline
    end
    
    rect rgb(200, 200, 200)
        note right of Backend: Stage 2: Plot Development
        Backend->>PlotWriter: Initialize with outline
        PlotWriter->>LLM: Request plot development
        LLM-->>PlotWriter: Return expanded plot
        PlotWriter-->>Backend: Return chapter structure
    end
    
    rect rgb(200, 200, 200)
        note right of Backend: Stage 3: Draft Writing
        Backend->>DraftWriter: Initialize with plot
        DraftWriter->>LLM: Request draft generation
        LLM-->>DraftWriter: Return draft text
        DraftWriter-->>Backend: Return draft content
    end
    
    Backend-->>Frontend: Return generated content
    Frontend-->>User: Display results
    
    User->>Frontend: Provide feedback/revisions
    Frontend->>Backend: Request modifications
    Backend->>DraftWriter: Apply revisions
    DraftWriter->>LLM: Request refinement
    LLM-->>DraftWriter: Return refined text
    DraftWriter-->>Backend: Return updated content
    Backend-->>Frontend: Return updated content
    Frontend-->>User: Display revised content
```

Sources: [readme.md:25-30](), [readme.md:114-140]()

## Technical Capabilities

LNGPT provides several key technical capabilities that differentiate it from simpler LLM-based text generation systems:

### Multi-Stage Generation Process

The system employs a three-stage approach to novel creation:

1. **Outline Writing**: Creates the overall story structure and major plot points
2. **Plot Development**: Expands the outline into detailed chapter-by-chapter plot descriptions
3. **Draft Writing**: Transforms plot descriptions into fully written narrative text

This staged approach enables the system to maintain coherence across long-form content spanning hundreds of thousands of words.

### Context Management

The system automatically manages context during the generation process, ensuring:

- Coherent narrative flow across chapters
- Consistent character development and plot progression
- Efficient use of LLM context windows to minimize token usage
- Parallel processing of different sections to increase generation speed

### LLM Provider Flexibility

LNGPT supports multiple LLM providers through a unified API layer:

- OpenAI models (GPT series)
- Baidu Wenxin models
- ZhipuAI models
- Doubao models
- Local LLM services

This flexibility allows users to choose the most appropriate model for their needs based on capabilities, cost, and availability.

### Deployment Options

The system can be deployed in several ways:

- Docker container for easy setup and portability
- Local installation for direct integration with local LLM services
- Configuration options for controlling generation parameters, API keys, and threading

Sources: [readme.md:71-110](), [readme.md:114-146]()

## Code Structure Overview

The following diagram shows the primary code entities and their relationships within the Long-Novel-GPT system:

```mermaid
graph LR
    subgraph "User Interface Layer"
        GradioApp["Gradio App Interface"]
        WebApp["Web Application Interface"]
    end

    subgraph "Core Components"
        PromptSystem["Prompt Processing System"]
        LLMAPILayer["LLM API Integration Layer"]
        Writers["Writer Classes"]
    end

    subgraph "Writer Hierarchy"
        BaseWriter["Base Writer Class"]
        OW["OutlineWriter Class"]
        PW["PlotWriter Class"]
        DW["DraftWriter Class"]
    end

    subgraph "LLM Providers"
        OAIAPI["OpenAI API Client"]
        WenxinAPI["Wenxin API Client"]
        ZhipuAPI["ZhipuAI API Client"]
        DoubaoAPI["Doubao API Client"]
        LocalAPI["Local LLM API Client"]
    end

    GradioApp & WebApp -->|"Uses"| Core Components
    PromptSystem -->|"Formats prompts for"| LLMAPILayer
    Writers -->|"Uses"| PromptSystem
    Writers -->|"Calls"| LLMAPILayer
    BaseWriter -->|"Extended by"| OW & PW & DW
    LLMAPILayer -->|"Abstracts"| OAIAPI & WenxinAPI & ZhipuAPI & DoubaoAPI & LocalAPI
```

Sources: [readme.md:19-30]()

## Conclusion

Long-Novel-GPT represents a sophisticated system for AI-assisted novel writing that bridges the gap between simple text generation and complex, coherent long-form narrative creation. By combining specialized components for different stages of the writing process with powerful LLM technologies, LNGPT enables users to generate, modify, and refine novel-length content while maintaining narrative coherence and quality.

For detailed information about the system's components, please refer to the following wiki pages:

- [Architecture](#2) - Detailed explanation of system architecture
- [Prompt Processing System](#2.1) - Details of the prompt management framework
- [Novel Generation Pipeline](#2.2) - In-depth look at the three-stage generation process
- [LLM Integration](#3) - Information about LLM provider integration
- [User Interfaces](#4) - Documentation on the different user interfaces

Sources: [readme.md:17-31](), [readme.md:114-146]()

---

