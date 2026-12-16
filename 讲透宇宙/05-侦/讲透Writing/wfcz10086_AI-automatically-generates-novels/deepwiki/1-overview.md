<!-- source: DeepWiki mcp.deepwiki.com · repo wfcz10086/AI-automatically-generates-novels · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



The AI Novel Writing Assistant is a productivity tool designed to accelerate novel creation through AI-powered content generation and sophisticated prompt management. This system enables authors and writing studios to efficiently produce high-quality novels by leveraging advanced AI language models with professionally crafted writing prompts.

For detailed system architecture information, see [System Architecture](#1.1). To learn about specific features, refer to [Key Features](#1.2). For setup instructions, check the [Getting Started](#1.3) guide.

## System Purpose

The AI Novel Writing Assistant serves as a comprehensive novel writing environment that:

1. Accelerates the writing process through AI-generated content
2. Maintains writing quality through specialized prompts and optimization tools
3. Organizes novel structure through hierarchical content management
4. Enhances productivity through specialized tools and shortcut systems
5. Provides versatility through support for multiple AI models

## High-Level System Overview

The following diagram illustrates the primary components of the AI Novel Writing Assistant:

```mermaid
graph TD
    subgraph "User Interface Components"
        WebUI["Web Interface"]
        PromptMgmt["Prompt Management"]
        NovelStructure["Novel Structure Management"]
        AITools["AI Optimization Tools"]
        EnhancementTools["Enhancement Tools"]
    end

    subgraph "Backend Components"
        Flask["Flask Server"]
        GenEndpoint["/gen Endpoint"]
        Gen2Endpoint["/gen2 Endpoint"]
    end

    subgraph "AI Services"
        DeepSeek["DeepSeek API"]
        OtherModels["Alternative AI Models"]
    end

    User(("Author/User")) --> WebUI
    WebUI --> PromptMgmt
    WebUI --> NovelStructure
    WebUI --> AITools
    WebUI --> EnhancementTools
    
    WebUI --> Flask
    Flask --> GenEndpoint
    Flask --> Gen2Endpoint
    
    GenEndpoint --> DeepSeek
    Gen2Endpoint --> DeepSeek
    GenEndpoint --> OtherModels
    Gen2Endpoint --> OtherModels
```

Sources: [README.md:104-106](). This diagram is derived from the system description and architecture information in the README file.

## Key Components

### Web Interface

The system provides a comprehensive web-based interface that integrates all the novel writing tools in one environment. It includes specialized views for outline creation, chapter planning, and content generation, along with various enhancement tools.

### Prompt Management System

At the core of the system is a sophisticated three-tier prompt management system designed specifically for novel writing:

```mermaid
graph TD
    subgraph "Prompt Management System"
        OutlinePrompts["Outline Prompts"]
        ChapterPrompts["Chapter Prompts"]
        ContentPrompts["Content Prompts"]
        VariableSystem["Variable Substitution System"]
    end
    
    OutlinePrompts --> ChapterPrompts
    ChapterPrompts --> ContentPrompts
    
    subgraph "Variables"
        Background["${background}"]
        Characters["${characters}"]
        Relationships["${relationships}"]
        Plot["${plot}"]
        Style["${style}"]
        Outline["${outline}"]
        ChapterOutline["${chapter_outline}"]
    end
    
    VariableSystem --> Background
    VariableSystem --> Characters
    VariableSystem --> Relationships
    VariableSystem --> Plot
    VariableSystem --> Style
    VariableSystem --> Outline
    VariableSystem --> ChapterOutline
```

Sources: [README.md:147-219]()

The prompt system uses variables like `${background}`, `${characters}`, and `${outline}` to dynamically incorporate novel-specific content into the prompts, creating contextually relevant generations.

### Novel Structure Management

The system organizes novel content in a hierarchical structure:

| Level | Purpose | Tools |
|-------|---------|-------|
| Outline | Story structure, plot points, character arcs | Mind map editor, AI generation, right-click optimization |
| Chapters | Chapter-by-chapter planning with key events | Mind map expansion, AI generation, right-click optimization |
| Content | Detailed narrative text | AI generation with context, right-click enhancement options |

Sources: [README.md:263-268]()

### AI Generation System

The core of the content generation system is built around two main API endpoints:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Web Interface"
    participant Flask as "Flask Backend"
    participant AI as "AI Models"
    
    User->>WebUI: Request Content Generation
    WebUI->>Flask: POST /gen with prompt
    Note right of WebUI: High-quality generation endpoint
    Flask->>AI: Forward request to AI model
    AI-->>Flask: Stream response
    Flask-->>WebUI: Stream response to UI
    WebUI-->>User: Display generated content
    
    User->>WebUI: Request Self-Optimization
    WebUI->>Flask: POST /gen2 with prompt
    Note right of WebUI: Self-optimization/iteration endpoint
    Flask->>AI: Forward request to AI model
    AI-->>Flask: Stream response
    Flask-->>WebUI: Stream response to UI
    WebUI-->>User: Display optimized content
```

Sources: [README.md:20-21]()

The system supports two main endpoints:
- `/gen`: For high-quality generation of outlines, chapters, and content
- `/gen2`: For AI self-optimization and book splitting functionality

### Enhancement Tools

The system includes several specialized tools to enhance the novel writing process:

1. **Mind Map Editor**: Visual creation of novel outlines and chapter structures
2. **Book Splitter**: Tool for analyzing and splitting books into chapters
3. **Theme Customization**: Personalized UI appearance
4. **Knowledge Base**: Management system for storing and reusing information
5. **Right-Click Menu System**: Context-sensitive optimization options
6. **Book Info Generator**: AI-assisted creation of book titles and summaries
7. **AI Optimizer**: Text enhancement and refinement tool

Sources: [README.md:115-142]()

## Workflow Overview

The typical workflow for using the AI Novel Writing Assistant follows these steps:

```mermaid
graph TD
    Start["Start New Project"] --> SetupBasics["Setup Basic Information"]
    SetupBasics --> GenerateTitleInfo["Generate Book Title & Info"]
    GenerateTitleInfo --> CreateOutline["Create Novel Outline"]
    CreateOutline --> ExpandChapters["Expand into Chapter Outlines"]
    ExpandChapters --> GenerateContent["Generate Chapter Content"]
    GenerateContent --> Optimize["Optimize Content"]
    Optimize --> Export["Export Completed Novel"]
    
    subgraph "Iterative Process"
        Optimize --> RefineOutline["Refine Outline"]
        RefineOutline --> ExpandChapters
    end
    
    subgraph "Tools Used"
        CreateOutline --- MindMap["Mind Map Editor"]
        CreateOutline --- PromptSystem["Outline Prompts"]
        ExpandChapters --- ChapterPrompts["Chapter Prompts"]
        GenerateContent --- ContentPrompts["Content Prompts"]
        Optimize --- RightClickMenu["Right-Click Menu"]
        Optimize --- AIOptimizer["AI Optimizer"]
    end
```

Sources: [README.md:242-268]()

## Technical Stack

The AI Novel Writing Assistant is built on the following technologies:

| Component | Technologies |
|-----------|--------------|
| Frontend | HTML, CSS, JavaScript, jQuery |
| Backend | Python, Flask |
| AI Integration | DeepSeek API, support for other LLMs |
| Data Storage | Local browser storage, JSON files |
| User Experience | Client-side rendering, event-driven UI |

Sources: [README.md:270-280]()

## Model Support

The system is designed to work with multiple AI language models:

1. DeepSeek (default)
2. ChatGPT
3. Other major models through configurable API endpoints

The model can be configured by modifying the appropriate API settings in the Flask application.

Sources: [README.md:285-304]()

For more detailed information about specific system components and features, please refer to the other sections of this documentation.

---

