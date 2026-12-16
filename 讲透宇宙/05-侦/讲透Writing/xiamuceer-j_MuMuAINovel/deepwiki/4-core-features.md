<!-- source: DeepWiki mcp.deepwiki.com · repo xiamuceer-j/MuMuAINovel · page 4 Core Features · fetched 2026-11-12 -->

# Core Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dockerfile
- README.md
- backend/.env.example
- backend/requirements.txt
- frontend/package.json
- frontend/src/pages/ProjectList.tsx
- frontend/src/pages/WorldSetting.tsx

</details>



This document provides a comprehensive overview of MuMuAINovel's core features and workflows. It describes the major functional capabilities of the system and how they integrate to support AI-assisted novel creation from initial concept through completed chapters.

For detailed API specifications, see [API Reference](#8). For AI integration details including prompt engineering and streaming, see [AI Integration](#5). For frontend component implementation, see [Frontend Guide](#6).

## Overview

MuMuAINovel provides several primary feature areas that work together to support the complete novel writing workflow:

| Feature | Primary Purpose | Key Components |
|---------|----------------|----------------|
| **Project Creation Wizard** | Guided AI-assisted project initialization | `wizard_stream.py`, `ProjectWizardNew.tsx` |
| **Inspiration Mode** | Conversational AI-assisted project creation | `inspiration.py`, `Inspiration.tsx` |
| **Outline Management** | Story structure planning and expansion | `outlines.py`, `Outline.tsx` |
| **Chapter Writing** | AI-generated chapter content with context awareness | `chapters.py`, `Chapters.tsx` |
| **Chapter Analysis** | Plot memory extraction and semantic storage | `PlotAnalyzer`, `ChapterAnalysis.tsx` |
| **Character Management** | Profiles, relationships, and organizations | `characters.py`, `Characters.tsx`, `Relationships.tsx` |
| **Writing Styles** | Customizable AI writing style presets | `WritingStyle` model, `WritingStyles.tsx` |

These features share common infrastructure including the `AIService` abstraction layer [backend/app/services/ai_service.py:20-50](), `PromptService` template system [backend/app/services/prompt_service.py:10-30](), and PostgreSQL database management for multi-user isolation [backend/app/database.py:15-40]().

## Feature Architecture

### Feature-to-Code Mapping

```mermaid
graph TB
    subgraph "Feature Layer"
        ProjectWizard["Project Creation Wizard"]
        InspirationMode["Inspiration Mode"]
        OutlineMgmt["Outline Management"]
        ChapterWrite["Chapter Writing"]
        ChapterAnalysis["Chapter Analysis System"]
        CharacterMgmt["Character & Relationship Management"]
        StyleMgmt["Writing Styles"]
    end
    
    subgraph "Frontend Components (frontend/src/pages/)"
        WizardUI["ProjectWizardNew.tsx"]
        InspirationUI["Inspiration.tsx"]
        OutlineUI["Outline.tsx"]
        ChapterUI["Chapters.tsx"]
        AnalysisUI["ChapterAnalysis.tsx"]
        CharacterUI["Characters.tsx<br/>Relationships.tsx<br/>Organizations.tsx"]
        StyleUI["WritingStyles.tsx"]
    end
    
    subgraph "Backend API Routes (backend/app/api/)"
        WizardAPI["wizard_stream.py<br/>/api/wizard-stream/*"]
        InspirationAPI["inspiration.py<br/>/api/inspiration/*"]
        OutlineAPI["outlines.py<br/>/api/outlines/*"]
        ChapterAPI["chapters.py<br/>/api/chapters/*"]
        CharacterAPI["characters.py<br/>/api/characters/*<br/>/api/relationships/*<br/>/api/organizations/*"]
        ProjectAPI["projects.py<br/>/api/projects/*"]
    end
    
    subgraph "Service Layer (backend/app/services/)"
        AIServiceLayer["ai_service.py<br/>AIService class"]
        PromptServiceLayer["prompt_service.py<br/>PromptService class"]
        PlotAnalyzerLayer["plot_analyzer.py<br/>PlotAnalyzer class"]
    end
    
    subgraph "Data Models (backend/app/models/)"
        ProjectModel["project.py<br/>Project"]
        OutlineModel["outline.py<br/>Outline"]
        ChapterModel["chapter.py<br/>Chapter"]
        CharacterModel["character.py<br/>Character<br/>CharacterRelationship<br/>Organization"]
        StyleModel["writing_style.py<br/>WritingStyle"]
        MemoryModel["memory.py<br/>Memory"]
    end
    
    ProjectWizard --> WizardUI
    InspirationMode --> InspirationUI
    OutlineMgmt --> OutlineUI
    ChapterWrite --> ChapterUI
    ChapterAnalysis --> AnalysisUI
    CharacterMgmt --> CharacterUI
    StyleMgmt --> StyleUI
    
    WizardUI --> WizardAPI
    InspirationUI --> InspirationAPI
    OutlineUI --> OutlineAPI
    ChapterUI --> ChapterAPI
    AnalysisUI --> ChapterAPI
    CharacterUI --> CharacterAPI
    StyleUI --> ProjectAPI
    
    WizardAPI --> AIServiceLayer
    InspirationAPI --> AIServiceLayer
    OutlineAPI --> AIServiceLayer
    ChapterAPI --> AIServiceLayer
    
    AIServiceLayer --> PromptServiceLayer
    ChapterAPI --> PlotAnalyzerLayer
    PlotAnalyzerLayer --> MemoryModel
    
    WizardAPI --> ProjectModel
    WizardAPI --> CharacterModel
    OutlineAPI --> OutlineModel
    ChapterAPI --> ChapterModel
    CharacterAPI --> CharacterModel
    ProjectAPI --> StyleModel
```

**Sources:** [backend/app/main.py:128-160](), [frontend/src/pages/ProjectList.tsx:45-53](), [backend/app/services/ai_service.py:20-40](), [README.md:67-77]()

### Feature Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant Wizard as "Project Wizard<br/>(wizard_stream.py)"
    participant Outline as "Outline Mgmt<br/>(outlines.py)"
    participant Chapter as "Chapter Writing<br/>(chapters.py)"
    participant Analyzer as "Plot Analyzer<br/>(plot_analyzer.py)"
    participant AI as "AIService"
    participant DB as "PostgreSQL & ChromaDB"
    
    Note over User,DB: Complete Novel Creation Flow
    
    User->>Wizard: "Start wizard (step 0-3)"
    Wizard->>AI: "generate_world_building()"
    AI-->>Wizard: "World data (SSE stream)"
    Wizard->>DB: "Save to Project fields"
    
    Wizard->>AI: "generate_characters()"
    AI-->>Wizard: "Character list (SSE stream)"
    Wizard->>DB: "Save to Character table"
    
    User->>Outline: "Generate Expansion Plan"
    Outline->>AI: "generate_expansion_plan()"
    AI-->>Outline: "Scene breakdowns"
    Outline->>DB: "Save to Outline structure"
    
    User->>Chapter: "Generate chapter 1"
    Chapter->>AI: "generate_chapter(outline, characters)"
    AI-->>Chapter: "Chapter content (SSE stream)"
    Chapter->>DB: "Save to Chapter table"
    
    Chapter->>Analyzer: "Analyze Chapter 1"
    Analyzer->>AI: "extract_memories()"
    AI-->>Analyzer: "Plot points & character arcs"
    Analyzer->>DB: "Store in ChromaDB (Vector)"
    
    User->>Chapter: "Generate chapter 2"
    Chapter->>Analyzer: "query_relevant_memories()"
    Analyzer-->>Chapter: "Context from Chapter 1"
    Chapter->>AI: "generate_chapter(context, outline)"
    AI-->>Chapter: "Chapter 2 content"
    Chapter->>DB: "Save to Chapter table"
```

**Sources:** [backend/app/api/wizard_stream.py:20-60](), [frontend/src/pages/WorldSetting.tsx:35-94](), [README.md:110-127]()

## Feature Details

### Project Creation Wizard
The wizard provides a 4-step guided process for initializing novel projects with AI assistance. It uses Server-Sent Events (SSE) to stream generation for world-building, characters, and initial outlines. Users can regenerate world settings via `wizardStreamApi.regenerateWorldBuildingStream` [frontend/src/pages/WorldSetting.tsx:50-84]().
For details, see [Project Creation Wizard](#4.1).

**Sources:** [backend/app/api/wizard_stream.py:1-50](), [frontend/src/pages/WorldSetting.tsx:35-120]()

### Inspiration Mode
A conversational alternative to the structured wizard. It allows users to iterate on ideas through a step-by-step dialogue with the AI, generating multiple options for themes, settings, and plots before finalizing a project [README.md:114]().
For details, see [Inspiration Mode](#4.2).

**Sources:** [backend/app/api/inspiration.py:10-40](), [README.md:114]()

### Outline Management
Supports the full lifecycle of story planning, including initial generation, manual CRUD operations, and reordering. It features two modes: one-to-one (simple chapter summaries) and one-to-many (detailed expansion).
For details, see [Outline Management](#4.3).

**Sources:** [backend/app/api/outlines.py:1-100](), [README.md:70]()

### Outline Expansion System
The expansion system takes a high-level outline and breaks it down into a detailed "Expansion Plan." This plan includes scene-by-scene breakdowns, character appearances, and specific plot beats to guide precise chapter generation.
For details, see [Outline Expansion System](#4.4).

**Sources:** [backend/app/api/outlines.py:230-300](), [README.md:119]()

### Chapter Writing
The core generation engine for novel content. It supports streaming generation, batch generation for multiple chapters, and smart context building that incorporates world settings, characters, and previous plot points. It includes word count limits [README.md:118]() and rewrite suggestions [README.md:120]().
For details, see [Chapter Writing](#4.5).

**Sources:** [backend/app/api/chapters.py:100-250](), [README.md:72]()

### Chapter Analysis System
Powered by the `PlotAnalyzer`, this system automatically extracts key plot points, character developments, and "memories" from generated chapters. These are stored in a semantic vector database (ChromaDB) [backend/requirements.txt:30]() to maintain long-term narrative consistency.
For details, see [Chapter Analysis System](#4.6).

**Sources:** [backend/app/services/plot_analyzer.py:1-100](), [backend/requirements.txt:30]()

### Character and Relationship Management
A comprehensive database for story actors. It manages detailed character profiles, complex multi-way relationships, and organizational hierarchies [README.md:71](). It also supports importing/exporting character and organization cards [README.md:123]().
For details, see [Character and Relationship Management](#4.7).

**Sources:** [backend/app/api/characters.py:1-150](), [README.md:123]()

### Writing Styles
Allows users to control the "voice" of the AI. It includes preset styles and allows for custom style creation [README.md:115]() by defining specific prompt instructions that are injected into the generation process.
For details, see [Writing Styles](#4.8).

**Sources:** [backend/app/models/writing_style.py:1-60](), [README.md:115]()

---

