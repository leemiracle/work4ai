<!-- source: DeepWiki mcp.deepwiki.com · repo duoyang666/ai_novel · page 2 AI Content Creation · fetched 2026-11-12 -->

# AI Content Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- chaishu/test.py
- vector/test.py

</details>



## Purpose and Scope

This document provides a comprehensive overview of the AI Content Creation subsystem within the 多样智能 (AI Novel) application. This subsystem enables users to generate, develop, and refine written content with AI assistance, primarily focusing on novel writing and creative content development. For information about knowledge management features that support content creation, see [Knowledge Management](#3), and for AI group chat capabilities, see [AI Group Chat](#4).

## Overview

The AI Content Creation subsystem offers tools for creating literary content using AI technologies. It implements a structured workflow for novel writing, character development, plot construction, and content refinement. This system leverages both knowledge databases and AI models to produce high-quality written content.

```mermaid
graph TD
    AIContentCreation["AI Content Creation"] --> NovelWritingSystem["Novel Writing System"]
    AIContentCreation --> CharacterAndPlot["Character and Plot Development"]
    AIContentCreation --> CreationLibrary["Creation Library"]
    
    NovelWritingSystem --> SynopsisGenerator["Synopsis Generator"]
    NovelWritingSystem --> OutlineGenerator["Outline Generator"]
    NovelWritingSystem --> ChapterGenerator["Chapter Generator"]
    NovelWritingSystem --> TextRefiner["Text Refiner"]
    
    CharacterAndPlot --> CharacterSettings["Character Settings"]
    CharacterAndPlot --> PlotDevelopment["Plot Development"]
    CharacterAndPlot --> WorldBuilding["World Building Settings"]
    
    CreationLibrary --> CustomInstructions["Custom Instructions"]
    CreationLibrary --> ChapterMemory["Chapter Memory"]
    CreationLibrary --> SettingLibrary["Setting Library"]
    
    SupportSystems["Support Systems"] --> VectorProcessing["Vector Processing"]
    SupportSystems --> BookAnalysis["Book Analysis (Chaishu)"]
    
    VectorProcessing -.-> |"Supports"| CreationLibrary
    BookAnalysis -.-> |"Supports"| CreationLibrary
```

Sources: README.md

## Key Components and Features

The AI Content Creation subsystem consists of several integrated components that work together to support the creative writing process:

| Component | Purpose | Core Features |
|-----------|---------|---------------|
| Novel Writing System | Generate complete novels | Synopsis, outline, chapter, and draft generation |
| Character and Plot Development | Create detailed character profiles and plot structures | Character settings, plot development, world-building |
| Creation Library | Store and organize creative content | Custom instructions, chapter memory, settings library |
| Book Analysis (Chaishu) | Analyze existing books for reference | Chapter splitting, content analysis, character extraction |
| Text Vectorization | Convert text to searchable vector format | Semantic search, reference retrieval |

Sources: README.md, chaishu/test.py, vector/test.py

## Novel Creation Workflow

The AI Content Creation system implements a structured workflow for novel creation, following a progressive refinement approach:

```mermaid
flowchart TD
    StartCreation["Start Creation"] --> GenerateSynopsis["Generate Synopsis"]
    GenerateSynopsis --> GenerateMainOutline["Generate Main Outline"]
    GenerateMainOutline --> GenerateChapterOutlines["Generate Chapter Outlines"]
    GenerateChapterOutlines --> GenerateDetailedOutlines["Generate Detailed Outlines"]
    GenerateDetailedOutlines --> GenerateDraftText["Generate Draft Text"]
    GenerateDraftText --> RefineText["Refine and Polish Text"]
    
    KnowledgeBase["Knowledge Base"] -.-> |"Reference"| GenerateMainOutline
    KnowledgeBase -.-> |"Reference"| GenerateChapterOutlines
    KnowledgeBase -.-> |"Reference"| GenerateDetailedOutlines
    
    BookAnalysisLibrary["Book Analysis Library"] -.-> |"Inspiration"| GenerateMainOutline
    BookAnalysisLibrary -.-> |"Character References"| GenerateDraftText
    
    CustomSettings["Custom Settings"] --> WorldSettings["World Settings"]
    CustomSettings --> CharSettings["Character Settings"]
    
    WorldSettings -.-> GenerateMainOutline
    WorldSettings -.-> GenerateChapterOutlines
    CharSettings -.-> GenerateChapterOutlines
    CharSettings -.-> GenerateDraftText
    
    PreviousChapters["Previous Chapters"] -.-> |"Consistency"| GenerateDraftText
```

Sources: README.md (lines 17-22, 90-92)

## Novel Writing System

The Novel Writing System is the core component for creating complete novels through an AI-assisted workflow. Added in the 2025-02-19 update, it provides a semi-automated process for novel creation.

### Key Features:

1. **Synopsis Generation**: Creates a concise summary of the novel concept
2. **Main Outline Generation**: Develops the primary story structure
3. **Chapter Outline Generation**: Breaks the story into chapters with brief descriptions
4. **Detailed Outline Generation**: Expands chapter outlines with scene details
5. **Draft Text Generation**: Converts outlines into narrative prose
6. **Text Refinement**: Polishes drafts through enhancement and editing

### Integration with Custom Settings

The system allows users to create and incorporate custom settings that influence the generated content:

- **World Settings**: Define the fictional world's rules, history, and environment
- **Character Settings**: Create detailed character profiles with personalities, backgrounds, and motivations
- **Global Settings**: Configure system-wide parameters that affect all content generation

Sources: README.md (lines 17-22, 66-69, 90-92)

## Character and Plot Development

The Character and Plot Development component provides tools for creating and managing characters and storylines.

### Character Creation Features:

1. **Real-time Character Generation**: Added in the 2025-03-06 update, this feature allows users to generate character profiles in real-time, which can be integrated with the AI Group Chat system
2. **Character Settings Library**: Stores character profiles for reuse in different projects
3. **Character Relationships**: Defines connections between characters

### Plot Development Features:

1. **Memory-based Plot Continuation**: Added in the 2025-03-06 update, this feature uses context memory to continue storylines consistently
2. **Plot Point Generation**: Creates key story events and turning points
3. **Emotional Arc Development**: Tracks character emotional progression

```mermaid
flowchart TD
    AIContentCreation["AI Content Creation"] --> ContentGenerators["Content Generators"]
    ContentGenerators --> SynopsisGenerator["Synopsis Generator"]
    ContentGenerators --> OutlineGenerator["Outline Generator"]
    ContentGenerators --> TextGenerator["Text Generator"]
    
    AIContentCreation --> SupportSystems["Support Systems"]
    SupportSystems --> BookAnalysis["Book Analysis (chai_load)"]
    SupportSystems --> TextVectorization["Text Vectorization (chroma_vector_add)"]
    
    BookAnalysis --> ChapterSplitting["Chapter Splitting (spile_file)"]
    BookAnalysis --> LLMAnalysis["LLM Analysis (get_llm_open_ai)"]
    
    TextVectorization --> Embeddings["Embeddings (HuggingFaceEmbeddings)"]
    TextVectorization --> VectorStorage["Vector Storage (Chroma)"]
    
    SupportSystems -.-> |"Enhances"| ContentGenerators
    BookAnalysis -.-> |"Provides References"| ContentGenerators
    TextVectorization -.-> |"Semantic Search"| ContentGenerators
```

Sources: README.md (lines 81-83), chaishu/test.py, vector/test.py

## Creation Library

The Creation Library stores and organizes various types of content for reuse in different projects. It serves as a central repository for creative assets.

### Components:

1. **Custom Instructions**: First added in the 2024-12-30 update, this component allows users to create and save their own writing instructions. Instructions can be used for various purposes:
   - Text expansion ("扩写")
   - Text refinement ("润写")
   - User-defined general instructions

2. **Chapter Memory**: Stores chapter content with context to maintain consistency across a novel

3. **Setting Library**: Added in the 2025-04-23 update, this component allows sharing of character, world-building, and outline settings

4. **Selective Text Editing**: Added in the 2025-04-12 update, this feature enables editing selected portions of text

### Technical Implementation

The Creation Library leverages two key support systems:

1. **Book Analysis System (Chaishu)**:
   - Implemented in chaishu/test.py
   - Uses chapter splitting algorithms to break books into analyzable sections
   - Applies AI analysis to extract characters, plot points, and writing styles
   - Generates reference material for new content creation

2. **Text Vectorization System**:
   - Implemented in vector/test.py
   - Uses HuggingFaceEmbeddings for text embedding generation
   - Stores vectors in a Chroma database for efficient retrieval
   - Provides semantic search capabilities to find relevant reference material

Sources: README.md (lines 119-120, 126-127, 39-40, 51-53), chaishu/test.py, vector/test.py

## Feature Evolution Timeline

The AI Content Creation system has evolved significantly over time, with new features added in successive updates:

| Date | Version | Key Features Added |
|------|---------|-------------------|
| 2024-12-30 | Internal test | Custom prompt words for text expansion and refinement |
| 2025-02-19 | Public test | Semi-automatic creation flow (synopsis → outlines → text → polish) |
| 2025-03-06 | Public test | Real-time character generation, memory-based plot continuation |
| 2025-03-16 | Public test | Chapter outline breakdown, enhanced book analysis library integration |
| 2025-03-22 | Public test | Default setting references to knowledge tags, emotion-based continuation |
| 2025-04-12 | Public test | Selected text editing, knowledge base reference linking |
| 2025-04-23 | Public test | Custom settings sharing (characters, world-building, outlines) |
| 2025-05-10 | Semi-formal | Guided novel creation, favorites list for content |

Sources: README.md (lines 16-72)

## Integration with Other Systems

The AI Content Creation subsystem integrates with other components of the 多样智能 application:

1. **Knowledge Management** ([Knowledge Management](#3)):
   - Leverages knowledge base content as references during content generation
   - Uses knowledge graph relationships to maintain consistency
   - References book analysis library for style and character inspiration

2. **AI Group Chat** ([AI Group Chat](#4)):
   - Character settings can be used in group chat role definitions
   - Group chat discussions can inspire story elements

3. **External AI Integration** ([External AI Integration](#5)):
   - Configurable AI platforms for different generation tasks
   - Supports various AI models with different strengths (creative writing, editing, etc.)
   - Custom model parameters for temperature, max tokens, etc.

Sources: README.md (lines 68-69, 81-83)

## Conclusion

The AI Content Creation subsystem of the 多样智能 application provides a comprehensive set of tools for AI-assisted content creation, with a primary focus on novel writing. Through its structured workflow, integration with knowledge management systems, and customizable settings, it enables users to create high-quality written content efficiently.

The system continues to evolve with new features and improvements, enhancing the creative possibilities for users while maintaining a focus on local operation and user privacy.

---

