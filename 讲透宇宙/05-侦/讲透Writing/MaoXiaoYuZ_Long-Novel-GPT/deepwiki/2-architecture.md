<!-- source: DeepWiki mcp.deepwiki.com · repo MaoXiaoYuZ/Long-Novel-GPT · page 2 Architecture · fetched 2026-11-12 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- core/backend.py
- core/frontend.py
- llm_api/__init__.py
- prompts/text-plot-examples.yaml
- readme.md

</details>



## Purpose and Scope

This document describes the high-level architecture of Long-Novel-GPT (LNGPT), explaining how its components interact to enable the generation of long-form novels using Large Language Models (LLMs) and Retrieval-Augmented Generation (RAG). For detailed information about how the system interfaces with LLM providers, see [LLM Integration](#3). For information about the user interfaces, see [User Interfaces](#4).

## System Overview

Long-Novel-GPT implements a novel generation system that follows a staged approach similar to human writing processes, breaking down the complex task of creating a cohesive, lengthy narrative into manageable steps with specialized components.

```mermaid
graph TD
    User["User"] -->|"Interacts with"| Frontend["Web Frontend"]
    Frontend -->|"Sends requests"| Backend["Backend API"]
    Backend -->|"Uses"| PromptSystem["Prompt Processing System"]
    Backend -->|"Orchestrates"| NovelWriters["Novel Writers"]
    Backend -->|"Calls"| LLMAPI["LLM API Layer"]
    
    NovelWriters -->|"Uses"| PromptSystem
    NovelWriters -->|"Calls"| LLMAPI
    
    subgraph "Novel Generation Pipeline"
        OutlineWriter["Outline Writer"]
        PlotWriter["Plot Writer"]
        DraftWriter["Draft Writer"]
    end
    
    NovelWriters --> OutlineWriter
    NovelWriters --> PlotWriter
    NovelWriters --> DraftWriter
    
    subgraph "LLM Providers"
        LLMAPI --> WenxinAPI["Baidu Wenxin API"]
        LLMAPI --> OpenAIAPI["OpenAI API"]
        LLMAPI --> ZhipuAIAPI["ZhipuAI API"]
        LLMAPI --> DoubaoAPI["Doubao API"]
        LLMAPI --> LocalLLM["Local LLM Service"]
    end
```

Sources:
- [readme.md:19-31]()
- [core/backend.py:1-35]()
- [llm_api/__init__.py:1-30]()

## Core Components

The system consists of the following major components:

### Backend Orchestration

The backend serves as the coordination center of the system, managing the state of novel creation and directing the flow between components. It provides key functions:

```mermaid
graph TD
    BackendAPI["Backend API"] -->|"Creates"| LoadWriter["load_novel_writer"]
    LoadWriter -->|"Instantiates"| NovelWriter["Novel Writer"]
    
    BackendAPI -->|"Calls"| CallWrite["call_write"]
    CallWrite -->|"Uses"| NovelWriter
    CallWrite -->|"Produces"| GeneratedContent["Generated Content"]
    
    BackendAPI -->|"Calls"| CallAccept["call_accept"] 
    CallAccept -->|"Updates"| WriterState["Writer State"]
    
    BackendAPI -->|"Orchestrates"| CallWriteLongNovel["call_write_long_novel"]
    CallWriteLongNovel -->|"Manages"| CompletePipeline["Complete Novel Pipeline"]
```

The backend serves several critical functions:

1. **Writer Management**: The `load_novel_writer` and `dump_novel_writer` functions [core/backend.py:11-54]() handle the initialization and serialization of writer objects.

2. **Content Generation**: The `call_write` function [core/backend.py:155-207]() manages the generation process, including prompt preparation, LLM interaction, and response processing.

3. **Content Application**: The `call_accept` function [core/backend.py:209-218]() applies generated content to the current state.

4. **Pipeline Orchestration**: The `call_write_long_novel` function [core/backend.py:55-142]() coordinates the multi-stage novel generation process.

Sources:
- [core/backend.py:1-218]()

### Novel Generation Pipeline

The system implements a three-stage pipeline for novel creation:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Frontend as "Web Frontend"
    participant Backend as "Backend API"
    participant OutlineWriter as "OutlineWriter"
    participant PlotWriter as "PlotWriter"
    participant DraftWriter as "DraftWriter"
    participant LLM as "LLM API"
    
    User->>Frontend: Input idea/feedback
    Frontend->>Backend: Request generation
    
    rect rgb(240, 240, 240)
        note right of Backend: Stage 1: Outline Creation
        Backend->>OutlineWriter: Initialize
        OutlineWriter->>LLM: Request outline generation
        LLM-->>OutlineWriter: Return outline
        OutlineWriter-->>Backend: Return structured outline
    end
    
    Backend-->>Frontend: Return generated content
    Frontend-->>User: Display results
    
    User->>Frontend: Provide feedback
    Frontend->>Backend: Request modifications
    
    rect rgb(240, 240, 240)
        note right of Backend: Stage 2: Plot Development
        Backend->>PlotWriter: Initialize with outline
        PlotWriter->>LLM: Request plot development
        LLM-->>PlotWriter: Return expanded plot
        PlotWriter-->>Backend: Return chapter structure
    end
    
    Backend-->>Frontend: Return generated content
    Frontend-->>User: Display results
    
    User->>Frontend: Provide feedback
    Frontend->>Backend: Request modifications
    
    rect rgb(240, 240, 240)
        note right of Backend: Stage 3: Draft Writing
        Backend->>DraftWriter: Initialize with plot
        DraftWriter->>LLM: Request draft generation
        LLM-->>DraftWriter: Return draft text
        DraftWriter-->>Backend: Return draft content
    end
    
    Backend-->>Frontend: Return generated content
    Frontend-->>User: Display results
```

Each stage has specialized functionality:

1. **Outline Writer**: Creates high-level outlines based on user ideas, establishing the core narrative structure with essential plot points.

2. **Plot Writer**: Expands outlines into detailed plot development, fleshing out chapter structures, character arcs, and scene sequences.

3. **Draft Writer**: Transforms plot elements into full narrative text, adding descriptions, dialogue, and stylistic elements.

The three-stage approach allows for iterative refinement at each level, with user feedback integrated throughout the process.

Sources:
- [readme.md:19-31]()
- [core/backend.py:11-35]()
- [core/frontend.py:364-367]()

### Writer System and Chunking Mechanism

The writer system manages text in chunks for efficient processing:

```mermaid
graph TD
    Writer["Writer Class"] -->|"Creates"| Chunks["Text Chunks"]
    Chunks -->|"Processed by"| LLM["Language Model"]
    LLM -->|"Updates"| Chunks
    Chunks -->|"Applied to"| XYPairs["XY Pairs"]
    
    subgraph "Chunking Process"
        GetChunk["get_chunk Method"]
        ApplyChunks["apply_chunks Method"]
        BatchWrite["batch_write_apply_text"]
    end
    
    Writer -->|"Uses"| GetChunk
    Writer -->|"Uses"| ApplyChunks
    Writer -->|"Uses"| BatchWrite
    
    subgraph "Writer Types"
        OutlineWriter["OutlineWriter"]
        PlotWriter["PlotWriter"]
        DraftWriter["DraftWriter"]
    end
    
    Writer -->|"Extended by"| OutlineWriter & PlotWriter & DraftWriter
```

Key aspects of the writer system:

1. **XY Pairs**: Stores input-output text pairs where X represents input (e.g., an outline or plot) and Y represents output (e.g., expanded plot or draft text).

2. **Chunk Management**: Divides text into manageable pieces defined by `x_chunk_length` and `y_chunk_length` parameters [core/backend.py:21-22]() for efficient processing.

3. **Context Preservation**: Maintains contextual coherence across chunks, ensuring narrative continuity even when processing text in segments.

4. **Selective Editing**: The `match_quote_text` function [core/backend.py:144-152]() enables targeted modifications to specific sections while preserving surrounding content.

Sources:
- [core/backend.py:11-54]()
- [core/backend.py:144-152]()

### LLM API Integration Layer

The system abstracts different LLM providers through a unified interface:

```mermaid
graph TD
    StreamChat["stream_chat Function"] -->|"Validates"| ModelConfig["ModelConfig"]
    ModelConfig -->|"Route to"| ProviderSelection{"Provider Selection"}
    
    ProviderSelection -->|"Wenxin"| WenxinAPI["stream_chat_with_wenxin"]
    ProviderSelection -->|"Doubao"| DoubaoAPI["stream_chat_with_doubao"]
    ProviderSelection -->|"ZhipuAI"| ZhipuAIAPI["stream_chat_with_zhipuai"]
    ProviderSelection -->|"OpenAI/Other"| OpenAIAPI["stream_chat_with_gpt"]
    
    WenxinAPI & DoubaoAPI & ZhipuAIAPI & OpenAIAPI -->|"Returns"| ChatMessages["ChatMessages Object"]
    
    subgraph "ChatMessages Functionality"
        ChatMessages -->|"Calculates"| TokenCount["Token Count"]
        ChatMessages -->|"Estimates"| Cost["API Cost"]
        ChatMessages -->|"Formats"| Response["Formatted Response"]
    end
```

The LLM API Layer provides:

1. **Model Configuration**: The `ModelConfig` class [llm_api/__init__.py:10-42]() validates API configurations and manages credentials.

2. **Unified Interface**: The `stream_chat` function [llm_api/__init__.py:44-99]() provides a common entry point for all LLM providers.

3. **Provider-Specific Handling**: Provider-specific functions like `stream_chat_with_wenxin`, `stream_chat_with_gpt`, etc. handle the unique requirements of each LLM API.

4. **Response Processing**: The `ChatMessages` class handles message formatting, token counting, and cost estimation.

5. **Caching**: The `@llm_api_cache()` decorator [llm_api/__init__.py:43]() enables response caching to reduce redundant API calls.

Sources:
- [llm_api/__init__.py:1-109]()

### Frontend Interface

The frontend provides user interfaces for interaction with the system:

```mermaid
graph TD
    GradioInterface["Gradio Interface"] -->|"Contains"| TabPages["Tab Pages"]
    
    TabPages -->|"Includes"| OutlineTab["Outline Tab"]
    TabPages -->|"Includes"| ChaptersTab["Chapters Tab"]
    TabPages -->|"Includes"| DraftTab["Draft Tab"]
    TabPages -->|"Includes"| SettingsTab["Settings Tab"]
    
    GradioInterface -->|"Uses"| EventHandlers["Event Handlers"]
    EventHandlers -->|"Calls"| BackendFunctions["Backend Functions"]
    
    GradioInterface -->|"Manages"| WriterState["Writer State"]
    WriterState -->|"Updates"| UIDisplay["UI Display"]
```

Key frontend components:

1. **Gradio Interface**: The primary user interface [core/frontend.py:39-431]() providing various tabs for different stages of novel creation.

2. **Writer State Management**: The `writer_state` variable [core/frontend.py:44]() tracks the current state of the novel creation process.

3. **Event Handlers**: Functions like `on_write_all` [core/frontend.py:382-386]() handle user interactions and trigger backend processing.

4. **Display Components**: Functions like `create_text_md` and `create_progress_md` [core/frontend.py:91-92]() render the current state for user viewing.

Sources:
- [core/frontend.py:1-431]()
- [readme.md:89-91]()

## Data Flow and State Management

The system employs a state-based architecture that maintains coherence throughout the novel generation process:

```mermaid
graph TD
    WriterState["Writer State"] -->|"Contains"| CurrentWriter["Current Writer Type"]
    WriterState -->|"Contains"| OutlineState["Outline State"]
    WriterState -->|"Contains"| ChaptersState["Chapters State"]
    WriterState -->|"Contains"| DraftState["Draft State"]
    
    OutlineState & ChaptersState & DraftState -->|"Contains"| XYPairs["XY Pairs"]
    OutlineState & ChaptersState & DraftState -->|"Contains"| ChunkSettings["Chunk Settings"]
    OutlineState & ChaptersState & DraftState -->|"Contains"| ApplyChunks["Apply Chunks"]
    
    Frontend["Frontend"] -->|"Updates"| WriterState
    Backend["Backend"] -->|"Processes"| WriterState
    Backend -->|"Returns Updated"| WriterState
    
    WriterState -->|"Rendered via"| TextMD["Text Markdown"]
    WriterState -->|"Rendered via"| ProgressMD["Progress Markdown"]
```

State management involves:

1. **Writer State**: A hierarchical state object that contains all information about the current novel generation process.

2. **Writer Type Switching**: Functions like `init_outline`, `init_chapters_w`, and `init_draft_w` [core/frontend.py:362-366]() handle transitions between writing stages.

3. **State Persistence**: The `save_states` and `load_states` functions [core/frontend.py:53-75]() enable saving and loading the complete state.

4. **Content Application**: The `call_accept` function [core/backend.py:209-218]() applies pending changes to the permanent state.

This state-based approach allows for seamless transitions between writing stages and provides a consistent model for both the frontend and backend components to operate on.

Sources:
- [core/frontend.py:44-75]()
- [core/backend.py:11-54]()
- [core/backend.py:209-218]()

## System Capabilities and Features

The Long-Novel-GPT system provides several key capabilities:

### Multi-Stage Novel Generation

The system supports a complete novel creation pipeline:

1. **Outline Creation**: High-level structuring of the novel's narrative arc, establishing core plot elements.

2. **Chapter Development**: Expanding outlines into detailed chapter structures with scene sequencing.

3. **Draft Writing**: Transforming structured plots into full narrative text with descriptions and dialogue.

4. **Iterative Refinement**: At each stage, users can provide feedback and request revisions, with the system intelligently applying changes.

### Long-Form Content Management

The system effectively manages extensive text through:

1. **Chunking**: Breaking content into manageable segments for processing while maintaining context.

2. **Parallel Processing**: The system can process multiple chunks simultaneously [readme.md:124-125](), accelerating content generation.

3. **Selective Editing**: Users can quote and modify specific sections without disrupting the entire narrative.

4. **Context Preservation**: The system maintains narrative coherence by providing appropriate context during generation.

### Multiple LLM Provider Support

The system integrates with various LLM providers:

1. **Baidu Wenxin**: Native support for Baidu's LLM services.

2. **OpenAI**: Integration with GPT models.

3. **ZhipuAI**: Support for ZhipuAI's models.

4. **Doubao**: Integration with Doubao models.

5. **Local Models**: Support for locally hosted LLM services [readme.md:93-110]().

Sources:
- [readme.md:19-146]()
- [llm_api/__init__.py:1-109]()

## System Limitations and Constraints

The system operates within certain limits:

1. **Token Constraints**: Maximum tokens per request is limited to 4,096 [llm_api/__init__.py:35-37]() to comply with LLM API constraints.

2. **Thread Limitations**: The number of parallel processing threads is configurable but limited by available resources [readme.md:124-125]().

3. **API Dependencies**: The system requires valid API credentials for the chosen LLM provider.

4. **Memory Management**: Large novels require careful management of memory resources, especially with multiple parallel threads.

Sources:
- [llm_api/__init__.py:35-37]()
- [readme.md:122-126]()

## Summary

The Long-Novel-GPT architecture implements a sophisticated, staged approach to novel generation that mirrors human writing processes. By breaking down the complex task of creating a coherent, lengthy narrative into manageable components with clear responsibilities and interfaces, the system enables the creation of long-form novels that maintain narrative consistency while allowing for flexible editing and refinement at multiple levels.

The core strength of the architecture lies in its:

1. **Modular Design**: Separate components for outline creation, plot development, and draft writing.
2. **Unified LLM Interface**: Abstraction layer that supports multiple LLM providers.
3. **Effective Text Management**: Chunking system that handles long-form content while preserving context.
4. **Iterative Refinement**: Support for targeted editing and feedback incorporation at each stage.
5. **State-Based Processing**: Consistent state model that maintains coherence throughout the generation process.

For more detailed information about specific components, see [Prompt Processing System](#2.1), [Novel Generation Pipeline](#2.2), [LLM Integration](#3), and [User Interfaces](#4).

---

