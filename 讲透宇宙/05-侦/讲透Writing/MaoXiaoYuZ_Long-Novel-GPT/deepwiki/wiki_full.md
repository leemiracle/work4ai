# Page: Overview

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

# Page: Architecture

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

# Page: Prompt Processing System

# Prompt Processing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/group.jpg
- prompts/baseprompt.py
- prompts/chat_utils.py
- prompts/prompt_utils.py

</details>



The Prompt Processing System is the central component of the Long-Novel-GPT framework that manages loading, formatting, and executing prompts through Large Language Models (LLMs). It handles the conversion of user inputs into properly structured prompts, manages context injection, executes LLM calls, and parses responses into usable formats. This system serves as the critical bridge between user intent and LLM capability.

For information about the novel generation pipeline that uses this system, see [Novel Generation Pipeline](#2.2).

## System Architecture Overview

The Prompt Processing System follows a modular architecture with clear separation of responsibilities:

```mermaid
graph TD
    subgraph "Prompt Processing System"
        main["baseprompt.main()"] -->|"Loads"| loadPrompt["load_prompt()"]
        main -->|"Parses"| parsePrompt["parse_prompt()"]
        main -->|"Extracts Keys"| parseInputKeys["parse_input_keys()"]
        main -->|"Cleans"| cleanTxt["clean_txt_content()"]
        main -->|"Chats"| chat["chat_utils.chat()"]
        main -->|"Parses Response"| parser["parser()"]
        
        loadPrompt -->|"Uses"| loadText["prompt_utils.load_text()"]
        parsePrompt -->|"Uses"| parseChat["pf_parse_chat()"]
        parser -->|"Uses"| matchCodeBlock["prompt_utils.match_code_block()"]
        chat -->|"Uses"| streamChat["stream_chat()"]
    end
    
    User["User Input"] -->|"Provided to"| main
    main -->|"Returns"| Result["Formatted Response"]
    
    subgraph "External Dependencies"
        streamChat -->|"Configures"| ModelConfig["ModelConfig"]
        parseChat -->|"Transforms to"| Messages["Message Format"]
    end
```

Sources:
- [prompts/baseprompt.py:69-102]()
- [prompts/baseprompt.py:26-30]()
- [prompts/chat_utils.py:9-18]()

## Prompt Processing Workflow

The system processes prompts through a well-defined workflow:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Main as "baseprompt.main()"
    participant LoadPrompt as "load_prompt()"
    participant ParsePrompt as "parse_prompt()"
    participant ParseKeys as "parse_input_keys()"
    participant Chat as "chat_utils.chat()"
    participant LLM as "LLM API"
    participant Parser as "parser()"
    
    Client->>Main: Call with model, dirname, user_prompt_text, **kwargs
    
    Main->>LoadPrompt: Load system_prompt
    LoadPrompt-->>Main: Return system prompt text
    Main->>ParsePrompt: Parse system prompt with kwargs
    ParsePrompt-->>Main: Return formatted system prompt
    
    alt Load from file
        Main->>LoadPrompt: Load user prompt from file
        LoadPrompt-->>Main: Return user prompt text
    else Direct input
        Main->>Main: Format as user message
    end
    
    Main->>ParsePrompt: Parse user prompt with kwargs
    ParsePrompt-->>Main: Return formatted user prompt
    
    Main->>ParseKeys: Extract context_input_keys
    ParseKeys-->>Main: Return context keys
    
    Main->>Main: Filter kwargs to context_kwargs
    Main->>LoadPrompt: Load context prompt
    LoadPrompt-->>Main: Return context prompt text
    Main->>ParsePrompt: Parse context prompt with context_kwargs
    ParsePrompt-->>Main: Return formatted context prompt
    
    Main->>Main: Combine prompts: system_prompt + context_prompt + user_prompt
    Main->>Chat: Send final prompt to LLM
    Chat->>LLM: Stream chat with model
    LLM-->>Chat: Return streamed response
    Chat-->>Main: Yield response_msgs
    
    Main->>Parser: Parse response
    Parser-->>Main: Return parsed text
    Main-->>Client: Yield final result
```

Sources:
- [prompts/baseprompt.py:69-102]()
- [prompts/baseprompt.py:26-30]()
- [prompts/baseprompt.py:32-54]()
- [prompts/chat_utils.py:9-18]()

## Prompt Loading and Parsing

### Prompt Loading

The system loads prompts from text files in a specified directory using the `load_prompt()` function:

```mermaid
graph TD
    subgraph "Prompt Loading Process"
        loadPrompt["load_prompt(dirname, name)"] -->|"Constructs path"| path["txt_path"]
        path -->|"Reads file using"| loadText["load_text()"]
        loadText -->|"Returns"| text["Prompt text"]
    end
```

The loading function is simple but critical, as it provides the raw text content for further processing:

```python
def load_prompt(dirname, name):
    txt_path = os.path.join(dirname, f"{name}.txt")
    text = load_text(txt_path)
    return text
```

Sources:
- [prompts/baseprompt.py:26-30]()
- [prompts/prompt_utils.py:106-120]()

### Context Key Extraction

Context keys are extracted from the prompt text using `parse_input_keys()`, which identifies special comment lines that specify required inputs:

```mermaid
graph TD
    subgraph "Context Key Extraction"
        parseInputKeys["parse_input_keys(text)"] -->|"Regex search"| match["Match input line"]
        match -->|"If found"| extract["Extract keys string"]
        extract -->|"Split and clean"| keys["List of keys"]
        match -->|"If not found"| empty["Empty list"]
    end
```

The function looks for comments in the format `// 输入：key1, key2, key3`:

```python
def parse_input_keys(text):
    match = re.search(r'//\s*输入：(.*?)(?:\n|$)', text)
    if not match:
        return []
    keys_str = match.group(1).strip()
    keys = [k.strip() for k in keys_str.split(',') if k.strip()]
    return keys
```

Sources:
- [prompts/baseprompt.py:57-67]()

### Prompt Parsing and Formatting

The `parse_prompt()` function transforms raw text into structured message format with dynamic content substitution:

```mermaid
graph TD
    subgraph "parse_prompt() Function"
        input["Raw prompt text"] -->|"clean_txt_content()"| cleaned["Cleaned text"]
        cleaned -->|"re.findall()"| formatKeys["Format keys {key1}, {key2}"]
        
        formatKeys -->|"Create"| formattedKwargs["formatted_kwargs"]
        kwargs["User kwargs"] -->|"Filter & Format"| formattedKwargs
        
        cleaned & formattedKwargs -->|"str.format()"| formattedText["Formatted text"]
        formattedText -->|"parse_chat()"| rawMessages["Raw message list"]
        
        rawMessages -->|"Remove __delete__ pairs"| finalMessages["Final message list"]
    end
```

The function performs several key operations:
1. Cleans the text content by removing comments
2. Identifies format keys (variables in `{key}` format)
3. Applies substitutions using provided kwargs
4. Converts the text into a structured message format for LLM interaction
5. Handles conditional message removal using the `__delete__` marker

Sources:
- [prompts/baseprompt.py:32-54]()
- [prompts/baseprompt.py:17-23]()

## Message Deletion and Conditional Content

The system supports conditional message inclusion through the `__delete__` marker mechanism:

```mermaid
graph TD
    subgraph "Message Deletion Logic"
        start["Start with message list"] -->|"Loop backward"| check["Check for __delete__"]
        check -->|"If found in user message"| assert["Assert valid deletion pattern"]
        assert -->|"If valid"| delete["Delete user+assistant pair"]
        delete -->|"Continue"| check
        check -->|"If not found"| finish["Return final messages"]
    end
```

This mechanism allows for dynamically removing parts of the conversation based on whether certain context variables are provided:

```python
# Message deletion logic
for i in range(len(messages)-2, -1, -1):
    if '__delete__' in messages[i]['content']:
        assert messages[i]['role'] == 'user' and messages[i+1]['role'] == 'assistant', "__delete__ must be in user's message"
        messages.pop(i)
        messages.pop(i)
```

Sources:
- [prompts/baseprompt.py:32-54](), specifically lines 48-52

## LLM Interaction

The system interacts with LLMs through the `chat()` function in `chat_utils.py`:

```mermaid
graph LR
    subgraph "LLM Interaction Flow"
        messages["Message list"] -->|"If prompt provided"| process["Process prompt"]
        process -->|"If parse_chat=True"| parseChat["Parse via pf_parse_chat()"]
        process -->|"If parse_chat=False"| appendMessage["Append as user message"]
        
        messages -->|"stream_chat()"| modelConfig["ModelConfig"]
        parseChat --> modelConfig
        appendMessage --> modelConfig
        
        modelConfig -->|"API request"| responseStream["Response stream"]
        responseStream -->|"Yield"| result["Chat result"]
    end
```

The `chat()` function provides a simple interface for sending prompts to the LLM and streaming the responses:

```python
def chat(messages, prompt, model:ModelConfig, parse_chat=False, response_json=False):
    if prompt:
        if parse_chat:
            messages = pf_parse_chat(prompt)
        else:
            messages = messages + [{'role': 'user', 'content': prompt}]

    result = yield from stream_chat(model, messages, response_json=response_json)
    return result
```

Sources:
- [prompts/chat_utils.py:9-18]()

## Response Parsing

The `parser()` function in `baseprompt.py` extracts relevant content from LLM responses:

```mermaid
graph TD
    subgraph "Response Parsing"
        responseMsgs["response_msgs"] -->|"Extract content"| content["Raw content"]
        content -->|"match_code_block()"| blocks["Code blocks"]
        
        blocks -->|"If blocks found"| join["Join blocks with newlines"]
        blocks -->|"If blocks empty"| useOriginal["Use original content"]
        
        join -->|"Return"| finalContent["Final content"]
        useOriginal -->|"Return"| finalContent
    end
```

This function specializes in extracting code blocks from LLM responses, or falling back to the raw response if no code blocks are found:

```python
def parser(response_msgs):
    content = response_msgs.response
    blocks = match_code_block(content)
    if blocks:
        concat_blocks = "\n".join(blocks)
        if concat_blocks.strip():
            content = concat_blocks
    return content
```

Sources:
- [prompts/baseprompt.py:7-14]()
- [prompts/prompt_utils.py:49-54]()

## Integration with Novel Generation Pipeline

The Prompt Processing System integrates with the broader Long-Novel-GPT system, serving as the foundation for novel generation:

```mermaid
graph TD
    subgraph "Long-Novel-GPT Integration"
        OutlineWriter["OutlineWriter"] -->|"Uses"| PPS["Prompt Processing System"]
        PlotWriter["PlotWriter"] -->|"Uses"| PPS
        DraftWriter["DraftWriter"] -->|"Uses"| PPS
        
        PPS -->|"Formats"| specializedPrompts["Specialized Prompts"]
        specializedPrompts -->|"Feed to"| LLM["LLM API Layer"]
        LLM -->|"Returns"| rawResponses["Raw Responses"]
        rawResponses -->|"Processed by"| PPS
        PPS -->|"Returns structured data to"| Writers["Writer Components"]
        
        Writers -->|"Generate"| novelContent["Novel Content"]
    end
```

The system enables:
1. Outline creation through specialized prompts
2. Plot development with contextual awareness
3. Draft generation with structured instructions
4. Iterative refinement based on feedback

Sources:
- High-level system architecture diagram from repository overview

## Key Components Reference

The following table summarizes the key components of the Prompt Processing System:

| Component | File Path | Description |
|-----------|-----------|-------------|
| `main()` | prompts/baseprompt.py | Main entry point that orchestrates prompt processing |
| `load_prompt()` | prompts/baseprompt.py | Loads prompt text from files |
| `parse_prompt()` | prompts/baseprompt.py | Parses and formats prompts with context variables |
| `parse_input_keys()` | prompts/baseprompt.py | Extracts required input keys from prompt text |
| `clean_txt_content()` | prompts/baseprompt.py | Removes comments and cleans text |
| `parser()` | prompts/baseprompt.py | Extracts content from LLM responses |
| `chat()` | prompts/chat_utils.py | Manages interaction with LLM models |
| `match_code_block()` | prompts/prompt_utils.py | Extracts code blocks from text content |
| `load_text()` | prompts/prompt_utils.py | Loads and decodes text from files |

Sources:
- [prompts/baseprompt.py]()
- [prompts/chat_utils.py]()
- [prompts/prompt_utils.py]()

## Conclusion

The Prompt Processing System provides a robust foundation for the Long-Novel-GPT framework, enabling structured communication with LLMs. By separating prompt loading, formatting, context management, and response parsing into distinct components, the system achieves a high degree of flexibility and maintainability. This architecture allows the novel generation components to focus on their specific tasks while delegating the complexities of LLM interaction to this specialized system.

---

# Page: Novel Generation Pipeline

# Novel Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/backend.py
- core/diff_utils.py
- core/draft_writer.py
- core/outline_writer.py
- core/writer.py
- llm_api/__init__.py

</details>



## Purpose and Scope

This document details the three-stage novel generation pipeline implemented in Long-Novel-GPT. The pipeline guides the AI through the process of outline creation, plot development, and draft writing, which mirrors the workflow of human authors. For information about the underlying prompt processing system, see [Prompt Processing System](#2.1).

## Overview of the Pipeline

The Long-Novel-GPT system employs a structured, multi-step approach to novel generation that breaks down the complex task of writing a cohesive long-form narrative into discrete, manageable stages.

```mermaid
flowchart TD
    subgraph "Novel Generation Pipeline"
        direction LR
        Start[Start] --> OutlineStage[Outline Stage]
        OutlineStage --> PlotStage[Plot Stage]
        PlotStage --> DraftStage[Draft Stage]
        
        subgraph "OutlineStage"
            direction TB
            O1["Generate Initial Outline"] --> O2["Review & Polish Outline"]
        end
        
        subgraph "PlotStage"
            direction TB
            P1["Expand Plot Details"] --> P2["Enhance Plot Complexity"]
        end
        
        subgraph "DraftStage"
            direction TB
            D1["Generate Draft Text"] --> D2["Polish Draft"]
        end
    end
    
    OutlineStage --> OutlineOutput["Structured chapter outline"]
    PlotStage --> PlotOutput["Detailed plot with character development"]
    DraftStage --> FinalNovel["Complete novel text"]
```

Sources:
- [core/backend.py:55-142]()

## Writer Class Hierarchy

The pipeline is implemented through a hierarchy of specialized writer classes, each responsible for a specific stage of the novel generation process.

```mermaid
classDiagram
    class Writer {
        +xy_pairs
        +global_context
        +model
        +sub_model
        +x_chunk_length
        +y_chunk_length
        +get_chunk()
        +get_chunks()
        +apply_chunks()
        +batch_write_apply_text()
        +map_text()
    }
    
    class OutlineWriter {
        +write()
        +split_chapters()
        +summary()
        +construct_xy_pairs()
    }
    
    class PlotWriter {
        +write()
    }
    
    class DraftWriter {
        +write()
        +summary()
    }
    
    Writer <|-- OutlineWriter
    Writer <|-- PlotWriter
    Writer <|-- DraftWriter
```

Sources:
- [core/writer.py:96-534]()
- [core/outline_writer.py:8-87]()
- [core/draft_writer.py:8-46]()

## Pipeline Execution Flow

The novel generation pipeline is orchestrated by the `call_write_long_novel` function, which defines a sequence of operations that guide the LLM through each stage of the writing process.

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Backend as "Backend"
    participant OutlineW as "OutlineWriter"
    participant PlotW as "PlotWriter"
    participant DraftW as "DraftWriter"
    participant LLM as "LLM API"
    
    Client->>Backend: Request novel generation
    
    rect rgb(240, 240, 240)
        note over Backend,OutlineW: Outline Stage
        Backend->>OutlineW: Initialize OutlineWriter
        OutlineW->>LLM: Generate outline
        LLM-->>OutlineW: Return outline text
        Backend->>OutlineW: Polish outline
        OutlineW->>LLM: Refine outline
        LLM-->>OutlineW: Return polished outline
        OutlineW->>Backend: Return chapter structure
    end
    
    rect rgb(240, 240, 240)
        note over Backend,PlotW: Plot Stage
        Backend->>PlotW: Initialize PlotWriter with outline
        PlotW->>LLM: Develop plot details
        LLM-->>PlotW: Return detailed plot
        Backend->>PlotW: Enhance plot
        PlotW->>LLM: Add complexity to plot
        LLM-->>PlotW: Return enhanced plot
        PlotW->>Backend: Return detailed plot structure
    end
    
    rect rgb(240, 240, 240)
        note over Backend,DraftW: Draft Stage
        Backend->>DraftW: Initialize DraftWriter with plot
        DraftW->>LLM: Generate draft text
        LLM-->>DraftW: Return draft content
        Backend->>DraftW: Polish draft
        DraftW->>LLM: Refine text quality
        LLM-->>DraftW: Return polished draft
        DraftW->>Backend: Return final novel text
    end
    
    Backend-->>Client: Return completed novel
```

Sources:
- [core/backend.py:55-142]()
- [core/backend.py:155-206]()

## Stage 1: Outline Creation

The first stage uses `OutlineWriter` to generate a high-level structure for the novel.

### Key Components
- **OutlineWriter Class**: Handles the creation and refinement of the novel's outline
- **Chapter Parsing**: Automatically identifies and structures chapters from generated text

### Process Flow
1. Generate an initial outline based on the provided summary
2. Review and refine the outline to improve narrative flow
3. Split the outline into structured chapters

```mermaid
flowchart TD
    Summary["Novel Summary"] --> OutlineWriter["OutlineWriter.write()"]
    OutlineWriter --> LLM["LLM API"]
    LLM --> GeneratedOutline["Generated Outline Text"]
    GeneratedOutline --> SplitChapters["OutlineWriter.split_chapters()"]
    SplitChapters --> ChapterStructure["Structured Chapter Outline"]
    ChapterStructure --> PolishOutline["Outline Refinement"]
    PolishOutline --> FinalOutline["Final Outline"]
```

Sources:
- [core/outline_writer.py:12-34]()
- [core/outline_writer.py:36-44]()

## Stage 2: Plot Development

The second stage expands the outline into a detailed plot using `PlotWriter`.

### Key Components
- **PlotWriter Class**: Handles the development and enhancement of the plot based on the outline
- **Plot Expansion**: Adds character development, scene details, and narrative elements

### Process Flow
1. Initialize `PlotWriter` with the outline from the previous stage
2. Expand the outline with detailed plot elements
3. Enhance the plot with additional complexity and narrative depth

Sources:
- [core/backend.py:80-96]()

## Stage 3: Draft Writing

The final stage transforms the detailed plot into a complete novel draft using `DraftWriter`.

### Key Components
- **DraftWriter Class**: Converts plot elements into fully realized novel text
- **Text Refinement**: Polishes the language, style, and flow of the draft

### Process Flow
1. Initialize `DraftWriter` with the detailed plot
2. Generate draft text that brings the plot to life
3. Refine and polish the draft for improved readability and quality

```mermaid
flowchart TD
    DetailedPlot["Detailed Plot"] --> DraftWriter["DraftWriter.write()"]
    DraftWriter --> LLM["LLM API"]
    LLM --> GeneratedDraft["Generated Draft Text"]
    GeneratedDraft --> MapText["DraftWriter.map_text()"]
    MapText --> AlignedContent["Plot-Text Alignment"]
    AlignedContent --> PolishDraft["Draft Refinement"]
    PolishDraft --> FinalDraft["Final Novel Text"]
```

Sources:
- [core/draft_writer.py:12-21]()
- [core/backend.py:99-114]()

## Chunking Mechanism

A key feature of the novel generation pipeline is its chunking system, which enables efficient processing of long-form text by breaking it into manageable pieces.

### Text Chunking Architecture

```mermaid
flowchart TD
    Novel["Complete Novel"] --> Chunks["Text Chunks"]
    
    subgraph "Chunk Processing"
        GetChunk["get_chunk()"] --> ProcessChunk["Process Individual Chunk"]
        ProcessChunk --> ApplyChunk["apply_chunks()"]
        GetChunks["get_chunks()"] --> BatchProcess["batch_write_apply_text()"]
        BatchProcess --> ApplyAllChunks["Apply All Changes"]
    end
    
    Chunks --> GetChunk
    Chunks --> GetChunks
    ApplyChunk --> UpdatedNovel["Updated Novel"]
    ApplyAllChunks --> UpdatedNovel
```

### Chunk Class Structure

The `Chunk` class represents a section of text with context:

```mermaid
classDiagram
    class Chunk {
        +chunk_pairs: tuple
        +source_slice: tuple
        +text_slice: tuple
        +edit()
        +x_chunk: str
        +y_chunk: str
        +x_chunk_context: str
        +y_chunk_context: str
    }
```

Sources:
- [core/writer.py:14-94]()
- [core/writer.py:168-206]()
- [core/writer.py:234-251]()

## Novel Generation Context Model

The pipeline maintains context throughout the generation process using a pair-based model:

```mermaid
flowchart TD
    subgraph "Context Model"
        XY["xy_pairs List"] --> X["x: Plot Content"]
        XY --> Y["y: Generated Text"]
        
        Chunk["Chunk Object"] --> SourceSlice["source_slice: Position in xy_pairs"]
        Chunk --> TextSlice["text_slice: Position within chunk"]
        Chunk --> ChunkPairs["chunk_pairs: Context content"]
    end
    
    XY --> Writer["Writer Classes"]
    Writer --> XYUpdate["Updated xy_pairs"]
    
    subgraph "Processing Flow"
        GetChunk["get_chunk()"] --> Write["write_text()"]
        Write --> MapText["map_text()"]
        MapText --> ApplyChunks["apply_chunks()"]
    end
```

Sources:
- [core/writer.py:96-134]()
- [core/writer.py:399-433]()

## Pipeline Orchestration

The backend functions orchestrate the entire novel generation pipeline, managing the state transitions between different stages.

### Key Backend Functions:

- **load_novel_writer**: Creates the appropriate writer instance based on current state
- **call_write**: Handles text generation using the current writer
- **call_accept**: Applies generated changes to the writer state
- **call_write_long_novel**: Controls the overall pipeline execution

```mermaid
flowchart TD
    subgraph "Backend Orchestration"
        LoadWriter["load_novel_writer()"] --> Writer["Writer Instance"]
        Writer --> CallWrite["call_write()"]
        CallWrite --> Generate["Generate Content"]
        Generate --> CallAccept["call_accept()"]
        CallAccept --> UpdatedState["Updated Writer State"]
        
        LongNovel["call_write_long_novel()"] --> ProgressControl["Control Pipeline Progress"]
        ProgressControl --> StageTransition["Stage Transitions"]
    end
    
    StageTransition --> LoadWriter
    UpdatedState --> NextOperation["Next Operation"]
    NextOperation --> StageTransition
```

Sources:
- [core/backend.py:11-34]()
- [core/backend.py:36-53]()
- [core/backend.py:155-207]()
- [core/backend.py:209-218]()
- [core/backend.py:55-142]()

## LLM Integration

The novel generation pipeline interfaces with various LLM providers through a unified API layer, allowing it to leverage different models for different generation tasks.

```mermaid
flowchart TD
    subgraph "Writer Classes"
        OutlineWriter["OutlineWriter"] 
        PlotWriter["PlotWriter"]
        DraftWriter["DraftWriter"]
    end
    
    OutlineWriter & PlotWriter & DraftWriter --> WriteText["write_text()"]
    WriteText --> ModelConfig["ModelConfig"]
    ModelConfig --> StreamChat["stream_chat()"]
    
    subgraph "LLM API Layer"
        StreamChat --> ProviderSelection{"Provider Selection"}
        ProviderSelection --> Wenxin["stream_chat_with_wenxin()"]
        ProviderSelection --> OpenAI["stream_chat_with_gpt()"]
        ProviderSelection --> ZhipuAI["stream_chat_with_zhipuai()"]
        ProviderSelection --> Doubao["stream_chat_with_doubao()"]
    end
    
    Wenxin & OpenAI & ZhipuAI & Doubao --> Response["LLM Response"]
    Response --> ChatMessages["ChatMessages Object"]
    ChatMessages --> Writer["Back to Writer Classes"]
```

Sources:
- [llm_api/__init__.py:10-47]()
- [llm_api/__init__.py:44-97]()
- [core/writer.py:400-433]()

## Error Handling and Edge Cases

The pipeline includes various error handling mechanisms to ensure robust operation:

1. **Empty Content Checks**: Validates that input content meets minimum requirements
2. **Chunk Size Verification**: Ensures that chunks stay within manageable sizes
3. **Mapping Validation**: Verifies that text mapping between stages preserves content integrity
4. **LLM Response Validation**: Handles cases where LLM responses might be incomplete or invalid

Sources:
- [core/draft_writer.py:14-17]()
- [core/outline_writer.py:15-22]()
- [core/writer.py:445-459]()

## Conclusion

The Novel Generation Pipeline in Long-Novel-GPT provides a structured approach to long-form novel creation, breaking down the complex task into manageable stages. By separating outline creation, plot development, and draft writing, the system can maintain coherence across longer narratives while providing appropriate context at each stage of the process.

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- backend/healthcheck.py
- docker_run.sh
- llm_api/baidu_api.py
- llm_api/chat_messages.py
- llm_api/openai_api.py

</details>



## Purpose and Scope

This document describes the LLM Integration component of Long-Novel-GPT, which provides a unified interface to multiple Large Language Model (LLM) providers. This abstraction layer handles authentication, request formatting, streaming responses, token counting, and cost calculation across different LLM APIs. For information about how this integration is used in novel generation, see [Novel Generation Pipeline](#2.2).

Sources: [llm_api/chat_messages.py](), [llm_api/baidu_api.py](), [llm_api/openai_api.py]()

## Architecture Overview

The LLM Integration layer serves as an abstraction between the application logic and various LLM provider APIs.

### LLM Provider Interface Diagram

```mermaid
graph TD
    Application["Application Logic"] -->|"Uses"| LLMInterface["LLM Interface"]
    
    LLMInterface -->|"Routes to"| ProviderSelector{"Provider Selection"}
    
    ProviderSelector -->|"wenxin/*"| WenxinAPI["stream_chat_with_wenxin()"]
    ProviderSelector -->|"gpt/*"| OpenAIAPI["stream_chat_with_gpt()"]
    ProviderSelector -->|"doubao/*"| DoubaoAPI["stream_chat_with_doubao()"]
    ProviderSelector -->|"zhipuai/*"| ZhipuAIAPI["stream_chat_with_zhipuai()"]
    ProviderSelector -->|"local/*"| LocalLLM["Local LLM Interface"]
    
    WenxinAPI -->|"API Request"| BaiduCloud["Baidu Wenxin API"]
    OpenAIAPI -->|"API Request"| OpenAICloud["OpenAI API"]
    DoubaoAPI -->|"API Request"| DoubaoCloud["Doubao API"]
    ZhipuAIAPI -->|"API Request"| ZhipuCloud["ZhipuAI API"]
    LocalLLM -->|"API Request"| LocalAPI["Local API Server"]
    
    ChatMessages["ChatMessages Class"] -.->|"Used by"| WenxinAPI & OpenAIAPI & DoubaoAPI & ZhipuAIAPI & LocalLLM
```

Sources: [llm_api/chat_messages.py:32-46](), [llm_api/baidu_api.py:24-44](), [llm_api/openai_api.py:26-63]()

## Provider-Specific Implementations

The system provides consistent implementations for different LLM providers. Each implementation follows a similar pattern:

1. Define model-specific pricing configuration
2. Implement a streaming chat function that handles:
   - Credential validation
   - API client initialization
   - Request formatting
   - Stream handling
   - Response formatting

### Baidu Wenxin API

Baidu Wenxin integration uses the `qianfan` library to interact with Baidu's LLM services.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant WenxinFunc as "stream_chat_with_wenxin()"
    participant QianfanClient as "qianfan.ChatCompletion"
    participant BaiduAPI as "Baidu Wenxin API"
    
    App->>WenxinFunc: "messages, model, ak, sk"
    WenxinFunc->>WenxinFunc: "Validate credentials"
    WenxinFunc->>QianfanClient: "Initialize(ak, sk)"
    
    alt "system message exists"
        WenxinFunc->>WenxinFunc: "Extract system message"
    end
    
    WenxinFunc->>QianfanClient: "do(model, messages, stream=True)"
    QianfanClient->>BaiduAPI: "API Request"
    
    WenxinFunc->>WenxinFunc: "Append assistant placeholder"
    
    loop "For each response chunk"
        BaiduAPI-->>QianfanClient: "Stream Response"
        QianfanClient-->>WenxinFunc: "Part of response"
        WenxinFunc->>WenxinFunc: "Append to content"
        WenxinFunc-->>App: "Yield updated messages"
    end
```

Sources: [llm_api/baidu_api.py:8-21](), [llm_api/baidu_api.py:24-44]()

### OpenAI API

The OpenAI integration provides additional features like proxy support and custom base URL configuration.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant GPTFunc as "stream_chat_with_gpt()"
    participant OpenAIClient as "OpenAI Client"
    participant OpenAIAPI as "OpenAI API"
    
    App->>GPTFunc: "messages, model, api_key, base_url, proxies"
    GPTFunc->>GPTFunc: "Validate api_key"
    
    alt "proxies provided"
        GPTFunc->>GPTFunc: "Create httpx_client with proxy"
    end
    
    GPTFunc->>OpenAIClient: "Initialize with client_params"
    
    alt "model is o1-preview with system"
        GPTFunc->>GPTFunc: "Convert system to user-assistant pair"
    end
    
    GPTFunc->>OpenAIClient: "chat.completions.create(model, messages, stream=True)"
    OpenAIClient->>OpenAIAPI: "API Request"
    
    GPTFunc->>GPTFunc: "Append assistant placeholder"
    
    loop "For each response chunk"
        OpenAIAPI-->>OpenAIClient: "Stream Response"
        OpenAIClient-->>GPTFunc: "Part of response"
        GPTFunc->>GPTFunc: "Append to content"
        GPTFunc-->>App: "Yield updated messages"
    end
```

Sources: [llm_api/openai_api.py:6-23](), [llm_api/openai_api.py:26-63]()

## ChatMessages System

The `ChatMessages` class extends Python's native `list` type to provide specialized functionality for managing LLM message exchanges.

```mermaid
classDiagram
    class List {
        +append()
        +__getitem__()
        +__add__()
    }
    
    class ChatMessages {
        +model: str
        +finished: bool
        +count_message_tokens()
        +get_estimated_tokens()
        +get_prompt_messages_hash()
        +cost: float
        +response: str
        +prompt_messages: list
        +currency_symbol: str
        +cost_info: str
        +print()
    }
    
    List <|-- ChatMessages
```

Key capabilities of the `ChatMessages` class include:

1. **Token Estimation**: Approximates token counts based on character types
2. **Cost Calculation**: Computes API costs based on token counts and provider pricing
3. **Message Management**: Provides easy access to prompt messages and responses
4. **Cost Reporting**: Formats cost information with appropriate currency symbols

### Token Estimation Logic

The system uses a character-based approach to estimate token counts:

```mermaid
graph TD
    Input["Input Text"] -->|"Pass to"| CountFunc["count_characters()"]
    
    CountFunc -->|"Identify"| ChineseChars["Chinese Characters"]
    CountFunc -->|"Identify"| EnglishChars["English Characters"]
    CountFunc -->|"Identify"| OtherChars["Other Characters"]
    
    ChineseChars -->|"Count"| ChineseCount["Chinese Count"]
    EnglishChars -->|"Count"| EnglishCount["English Count"] 
    OtherChars -->|"Count"| OtherCount["Other Count"]
    
    ChineseCount -->|"÷ 2"| ChineseTokens["Chinese Tokens"]
    EnglishCount -->|"÷ 5"| EnglishTokens["English Tokens"]
    OtherCount -->|"÷ 2"| OtherTokens["Other Tokens"]
    
    ChineseTokens & EnglishTokens & OtherTokens -->|"Sum"| TotalTokens["Total Estimated Tokens"]
```

Sources: [llm_api/chat_messages.py:6-19](), [llm_api/chat_messages.py:65-71]()

### Cost Calculation

The cost calculation considers:
- Different rates for input (prompt) vs. output (completion) tokens
- Provider-specific pricing for each model
- Currency symbols for proper cost display

```python
@property
def cost(self):
    if len(self) == 0:
        return 0
    
    if self.model in model_config:
        return model_config[self.model]["Pricing"][0] * self[:-1].count_message_tokens() / 1_000 + \
               model_config[self.model]["Pricing"][1] * self[-1:].count_message_tokens() / 1_000
    elif self.model in model_prices:
        return (
            model_prices[self.model]["input_cost_per_token"] * self[:-1].count_message_tokens() +
            model_prices[self.model]["output_cost_per_token"] * self[-1:].count_message_tokens()
        )
    return 0
```

Sources: [llm_api/chat_messages.py:78-90]()

## Model Configuration

Each provider module defines a configuration dictionary with pricing information:

### Baidu Wenxin Configuration

```python
wenxin_model_config = {
    "ERNIE-3.5-8K": {
        "Pricing": (0.0008, 0.002),  # (Input price, Output price)
        "currency_symbol": '￥',
    },
    "ERNIE-4.0-8K": {
        "Pricing": (0.03, 0.09),
        "currency_symbol": '￥',
    },
    "ERNIE-Novel-8K": {
        "Pricing": (0.04, 0.12),
        "currency_symbol": '￥',
    }
}
```

Sources: [llm_api/baidu_api.py:8-21]()

### OpenAI Configuration

```python
gpt_model_config = {
    "gpt-4o": {
        "Pricing": (2.50/1000, 10.00/1000),
        "currency_symbol": '$',
    },
    "gpt-4o-mini": {
        "Pricing": (0.15/1000, 0.60/1000),
        "currency_symbol": '$',
    },
    "o1-preview": {
        "Pricing": (15/1000, 60/1000),
        "currency_symbol": '$',
    },
    "o1-mini": {
        "Pricing": (3/1000, 12/1000),
        "currency_symbol": '$',
    },
}
```

Sources: [llm_api/openai_api.py:6-23]()

## Environment Configuration

The LLM Integration is configured through environment variables that specify API credentials and available models:

| Provider | Configuration Variables | Description |
|----------|-------------------------|-------------|
| Baidu Wenxin | `WENXIN_AK`, `WENXIN_SK`, `WENXIN_AVAILABLE_MODELS` | API credentials and available models |
| OpenAI | `GPT_BASE_URL`, `GPT_API_KEY`, `GPT_AVAILABLE_MODELS` | API base URL, credentials, and available models |
| Doubao | `DOUBAO_API_KEY`, `DOUBAO_ENDPOINT_IDS`, `DOUBAO_AVAILABLE_MODELS` | API credentials, endpoint IDs, and available models |
| ZhipuAI | `ZHIPUAI_API_KEY`, `ZHIPUAI_AVAILABLE_MODELS` | API credentials and available models |
| Local LLM | `LOCAL_BASE_URL`, `LOCAL_API_KEY`, `LOCAL_AVAILABLE_MODELS` | Local API server URL, credentials, and available models |
| Default | `DEFAULT_MAIN_MODEL`, `DEFAULT_SUB_MODEL` | Default models for main and sub tasks |

Sources: [.env.example:54-87]()

## API Cost Management

The system includes functionality to control API costs:

```mermaid
graph TD
    CostTracking["Cost Tracking"] -->|"Implemented by"| ChatMessages["ChatMessages Class"]
    CostLimits["Cost Limits"] -->|"Configured by"| EnvVars["Environment Variables"]
    
    EnvVars -->|"Sets"| HourlyLimit["API_HOURLY_LIMIT_RMB"]
    EnvVars -->|"Sets"| DailyLimit["API_DAILY_LIMIT_RMB"]
    EnvVars -->|"Sets"| ExchangeRate["API_USD_TO_RMB_RATE"]
    
    ChatMessages -->|"Calculates"| TokenCounts["Token Counts"]
    TokenCounts -->|"Input to"| CostCalc["Cost Calculation"]
    
    ModelPricing["Model Pricing"] -->|"Input to"| CostCalc
    CostCalc -->|"Outputs"| TotalCost["Total API Cost"]
    
    TotalCost -->|"Compared to"| HourlyLimit
    TotalCost -->|"Compared to"| DailyLimit
```

Key environment variables for cost management:

```
API_HOURLY_LIMIT_RMB=100
API_DAILY_LIMIT_RMB=500
API_USD_TO_RMB_RATE=7
```

Sources: [.env.example:46-51](), [llm_api/chat_messages.py:78-111]()

## Usage Example

Here's an example of how the LLM Integration layer is typically used in the application:

```python
# Initialize messages
messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Tell me about yourself."}
]

# Create ChatMessages object
chat_messages = ChatMessages(messages, model="gpt-4o")

# Stream chat response
for updated_messages in stream_chat_with_gpt(
    messages=chat_messages,
    model="gpt-4o",
    api_key="your-api-key"
):
    # Process streaming response
    current_response = updated_messages[-1]['content']
    print(current_response, end="\r")

# Get cost information after completion
print(f"API call cost: {chat_messages.cost_info}")
```

The integration system provides a consistent interface regardless of which LLM provider is being used, allowing the rest of the application to work with LLMs in a provider-agnostic manner.

For more details on provider-specific features and the ChatMessages system, see [ChatMessages System](#3.1) and [API Configuration](#3.2).

---

# Page: ChatMessages System

# ChatMessages System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- llm_api/baidu_api.py
- llm_api/chat_messages.py
- prompts/chat_utils.py

</details>



## Purpose and Scope

The ChatMessages System is a core component of the Long-Novel-GPT architecture that provides a specialized data structure for managing conversational histories between users and language models. It extends Python's built-in `list` type with functionality for tracking LLM interactions, estimating token usage, calculating API costs, and providing conversation management utilities. This document details how the ChatMessages class works and how it interacts with different LLM providers within the system.

For information about the overall LLM integration architecture, see [LLM Integration](#3).

## System Overview

The ChatMessages class serves as a foundation for all LLM interactions in Long-Novel-GPT, enabling the system to:

1. Track conversation history in a standardized format
2. Estimate token usage for both input and output messages
3. Calculate API costs based on provider-specific pricing models
4. Provide convenient methods for accessing and manipulating conversation data

```mermaid
classDiagram
    List <|-- ChatMessages
    ChatMessages : -model str
    ChatMessages : -finished bool
    ChatMessages : +__init__(args, model)
    ChatMessages : +__getitem__(index)
    ChatMessages : +__add__(other)
    ChatMessages : +count_message_tokens()
    ChatMessages : +get_estimated_tokens()
    ChatMessages : +get_prompt_messages_hash()
    ChatMessages : +copy()
    ChatMessages : +response
    ChatMessages : +prompt_messages
    ChatMessages : +cost
    ChatMessages : +currency_symbol
    ChatMessages : +cost_info
    ChatMessages : +print()
```

Sources: [llm_api/chat_messages.py:33-116]()

## Key Components and Design

### Base Class Structure

ChatMessages inherits from Python's `list` class and stores a sequence of message dictionaries, each containing 'role' and 'content' keys that represent a conversation between a user and an LLM.

The class overrides key list methods to ensure proper behavior with its extended functionality:
- `__getitem__`: Returns a ChatMessages instance for slice operations
- `__add__`: Returns a ChatMessages instance when combined with another list
- `copy()`: Creates a deep copy while preserving the model attribute

```python
# Example of a ChatMessages instance structure
messages = ChatMessages(model="ERNIE-4.0-8K")
messages.append({"role": "system", "content": "You are a novel writing assistant."})
messages.append({"role": "user", "content": "Help me develop a character."})
messages.append({"role": "assistant", "content": "Let's start by defining..."})
```

Sources: [llm_api/chat_messages.py:33-63]()

### Token Estimation

The system estimates token usage through character counting, which is crucial for managing context windows and calculating costs. The algorithm handles different character types with varying token ratios:

```mermaid
flowchart TD
    A["count_message_tokens()"] --> B["get_estimated_tokens()"]
    B --> C["For each message in list"]
    C --> D["For each key-value in message"]
    D --> E["count_characters(value)"]
    E --> F["Count Chinese, English, and Other characters"]
    F --> G["Calculate tokens: Chinese÷2 + English÷5 + Other÷2"]
    G --> H["Sum tokens across all messages"]
    H --> I["Return total estimated tokens"]
```

Sources: [llm_api/chat_messages.py:6-19](), [llm_api/chat_messages.py:65-71]()

### Model Configuration and Cost Calculation

ChatMessages integrates with pricing configurations from multiple LLM providers to calculate API costs:

```mermaid
flowchart TD
    A["ChatMessages.cost property"] --> B{"Is list empty?"}
    B -->|"Yes"| C["Return 0"]
    B -->|"No"| D{"Is model in model_config?"}
    D -->|"Yes"| E["Calculate using input/output pricing:\nprompt_cost + completion_cost"]
    D -->|"No"| F{"Is model in model_prices?"}
    F -->|"Yes"| G["Calculate using model_prices:\ninput_price × input_tokens + output_price × output_tokens"]
    F -->|"No"| C
    E --> H["Return cost value"]
    G --> H
```

The system dynamically loads model configurations from multiple providers:

```mermaid
flowchart LR
    A["ChatMessages class"] --> B["Load model configurations"]
    B --> C["wenxin_model_config"]
    B --> D["doubao_model_config"]
    B --> E["gpt_model_config"]
    B --> F["zhipuai_model_config"]
    C & D & E & F --> G["Update model_config dictionary"]
    G --> H["Use for cost calculation"]
```

Sources: [llm_api/chat_messages.py:25-31](), [llm_api/chat_messages.py:41-46](), [llm_api/chat_messages.py:78-90](), [llm_api/baidu_api.py:8-21]()

### Accessing Conversation Data

ChatMessages provides properties for convenient access to conversation data:

- `response`: Returns the content of the last assistant message
- `prompt_messages`: Returns all messages except the last assistant response
- `cost_info`: Returns a formatted string with model name and cost
- `currency_symbol`: Returns the currency symbol for the model's pricing

```python
# Accessing conversation data
messages = ChatMessages([...], model="gpt-3.5-turbo")
assistant_response = messages.response  # Get the assistant's response
prompt_only = messages.prompt_messages  # Get all messages except assistant's response
cost_display = messages.cost_info       # Get formatted cost with currency symbol
```

Sources: [llm_api/chat_messages.py:92-110]()

## Integration with LLM Providers

The ChatMessages system integrates with various LLM provider APIs through a common interface:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant StreamChat as "stream_chat() function"
    participant Provider as "Provider API (e.g., stream_chat_with_wenxin)"
    participant ChatMsg as "ChatMessages"
    
    App->>StreamChat: "Call with messages and model config"
    StreamChat->>Provider: "Route to appropriate provider API"
    Provider->>ChatMsg: "Initialize or update ChatMessages"
    Provider-->>App: "Stream response in chunks"
    App->>ChatMsg: "Access response, token counts, costs"
```

For example, in the Baidu API implementation, ChatMessages is used to:
1. Track the conversation history
2. Store the streaming response as it arrives
3. Yield the updated messages after each chunk is received

Sources: [llm_api/baidu_api.py:24-44](), [prompts/chat_utils.py:9-18]()

## Usage Example in Long-Novel-GPT

The following sequence diagram illustrates how ChatMessages is used within the broader Long-Novel-GPT system:

```mermaid
sequenceDiagram
    participant User as "User Interface"
    participant Writer as "Writer Class"
    participant Chat as "chat() function"
    participant StreamChat as "stream_chat()"
    participant ChatMsg as "ChatMessages"
    participant LLM as "LLM Provider"
    
    User->>Writer: "Request novel generation"
    Writer->>Chat: "Prepare prompts and call chat()"
    Chat->>StreamChat: "Send messages to stream_chat()"
    StreamChat->>ChatMsg: "Create/update ChatMessages object"
    StreamChat->>LLM: "Send API request"
    LLM-->>StreamChat: "Stream response chunks"
    StreamChat->>ChatMsg: "Update with response chunks"
    StreamChat-->>Chat: "Yield updated ChatMessages"
    Chat-->>Writer: "Process response"
    Writer-->>User: "Return generated content"
    User->>Writer: "Check token usage/cost"
    Writer->>ChatMsg: "Access cost_info and token counts"
    ChatMsg-->>User: "Display usage statistics"
```

Sources: [prompts/chat_utils.py:9-18]()

## Implementation Details

### Message Structure

Each message in a ChatMessages instance follows the standard LLM message format:

```python
{
    "role": "<role>",  # One of: 'system', 'user', 'assistant'
    "content": "<content>"  # The actual message text
}
```

The system relies on this standardized format for compatibility with various LLM providers.

### Token Count Implementation

The token counting function uses regular expressions to categorize characters:

```mermaid
flowchart TD
    A["count_characters(text)"] --> B["Create regex patterns for\nChinese, English, and Other characters"]
    B --> C["Match patterns against text"]
    C --> D["Count characters in each category"]
    D --> E["Return character counts"]
```

This approach provides a reasonable approximation of token counts across different languages, which is important for the multilingual capabilities of Long-Novel-GPT.

Sources: [llm_api/chat_messages.py:6-19]()

## Summary

The ChatMessages system is a critical component in Long-Novel-GPT's LLM integration layer, providing:

1. A standardized data structure for LLM conversations
2. Token estimation and cost calculation
3. Utilities for conversation management and data access
4. Integration with multiple LLM providers

Its design enables Long-Novel-GPT to work with diverse language models while maintaining consistent tracking of usage and costs.

Sources: [llm_api/chat_messages.py:33-116](), [llm_api/baidu_api.py:24-44]()

---

# Page: API Configuration

# API Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- backend/backend_utils.py
- backend/healthcheck.py
- docker_build.sh
- docker_run.sh

</details>



This page explains how to configure the various Large Language Model (LLM) providers in Long-Novel-GPT. It covers setting up API keys, selecting available models, and managing provider-specific settings. For information about how the system interacts with these LLMs after configuration, see [LLM Integration](#3) and the [ChatMessages System](#3.1).

## Supported LLM Providers

Long-Novel-GPT supports multiple LLM providers through a unified abstraction layer:

1. **Wenxin (Baidu)** - Baidu's ERNIE model family
2. **Doubao** - Chinese LLM service with pro and lite models
3. **GPT (OpenAI)** - OpenAI's GPT models 
4. **Zhipuai** - Chinese AI company offering GLM models
5. **Local Models** - Self-hosted LLM services via compatible APIs

## Configuration System Overview

Long-Novel-GPT uses environment variables for configuration, which can be set in a `.env` file in the root directory. The system loads these variables and creates provider-specific configurations that are used to connect to the various LLM APIs.

### API Configuration Architecture

```mermaid
graph TD
    EnvFile[".env File"] --> EnvVars["Environment Variables"]
    EnvVars --> ProviderConfigs["Provider Configurations"]
    ProviderConfigs --> WenxinConfig["wenxin: {ak, sk, available_models}"]
    ProviderConfigs --> DoubaoConfig["doubao: {api_key, endpoint_ids, available_models}"]
    ProviderConfigs --> GPTConfig["gpt: {base_url, api_key, available_models}"]
    ProviderConfigs --> ZhipuaiConfig["zhipuai: {api_key, available_models}"]
    ProviderConfigs --> LocalConfig["local: {base_url, api_key, available_models}"]
    
    EnvVars --> DefaultModels["Default Models"]
    DefaultModels --> DefaultMainModel["DEFAULT_MAIN_MODEL"]
    DefaultModels --> DefaultSubModel["DEFAULT_SUB_MODEL"]
    
    WenxinConfig & DoubaoConfig & GPTConfig & ZhipuaiConfig & LocalConfig --> APISettings["config.API_SETTINGS dictionary"]
    
    APISettings --> GetModelConfig["backend_utils.get_model_config_from_provider_model()"]
    ProviderModelString["provider/model string\n(e.g., 'wenxin/ERNIE-Novel-8K')"] --> GetModelConfig
    
    GetModelConfig --> ModelConfig["llm_api.ModelConfig object"]
    
    ModelConfig --> StreamChat["llm_api.stream_chat() function"]
    StreamChat --> ProviderAPI["Provider-specific API call"]
```

Sources: [.env.example:1-88](), [backend/backend_utils.py:1-22]()

## Provider-Specific Configuration

### Wenxin (Baidu)

Baidu's Wenxin API requires an API key (AK) and secret key (SK).

Configuration variables:
- `WENXIN_AK`: API Key from Baidu
- `WENXIN_SK`: Secret Key from Baidu
- `WENXIN_AVAILABLE_MODELS`: Comma-separated list of available models

Example:
```
WENXIN_AK=your_api_key
WENXIN_SK=your_secret_key
WENXIN_AVAILABLE_MODELS=ERNIE-Novel-8K,ERNIE-4.0-8K,ERNIE-3.5-8K
```

To obtain API keys, visit the [Baidu AI Studio console](https://console.bce.baidu.com/qianfan/ais/console/applicationConsole/application).

Sources: [.env.example:54-58]()

### Doubao

Doubao has a unique configuration requirement: each model must have a corresponding endpoint ID.

Configuration variables:
- `DOUBAO_API_KEY`: API Key from Doubao
- `DOUBAO_ENDPOINT_IDS`: Comma-separated list of endpoint IDs (one per model)
- `DOUBAO_AVAILABLE_MODELS`: Comma-separated list of available models

Example:
```
DOUBAO_API_KEY=your_api_key
DOUBAO_ENDPOINT_IDS=endpoint_id_1,endpoint_id_2
DOUBAO_AVAILABLE_MODELS=doubao-pro-32k,doubao-lite-32k
```

The system matches each model with its corresponding endpoint ID by position in the respective lists.

Sources: [.env.example:60-65](), [backend/backend_utils.py:8-12]()

### GPT (OpenAI)

OpenAI's GPT API requires an API key and can optionally use a custom base URL.

Configuration variables:
- `GPT_BASE_URL`: Optional custom base URL for the API
- `GPT_API_KEY`: API Key from OpenAI
- `GPT_AVAILABLE_MODELS`: Comma-separated list of available models

Example:
```
GPT_BASE_URL=https://api.openai.com/v1
GPT_API_KEY=your_api_key
GPT_AVAILABLE_MODELS=gpt-4o,gpt-4o-mini
```

Sources: [.env.example:67-70]()

### Zhipuai

Zhipuai requires an API key to access their GLM models.

Configuration variables:
- `ZHIPUAI_API_KEY`: API Key from Zhipuai
- `ZHIPUAI_AVAILABLE_MODELS`: Comma-separated list of available models

Example:
```
ZHIPUAI_API_KEY=your_api_key
ZHIPUAI_AVAILABLE_MODELS=glm-4-air,glm-4-flashx
```

Sources: [.env.example:80-82]()

### Local Models

Configuration for self-hosted LLM services that implement an OpenAI-compatible API.

Configuration variables:
- `LOCAL_BASE_URL`: Base URL for the local API
- `LOCAL_API_KEY`: API Key for the local service
- `LOCAL_AVAILABLE_MODELS`: Comma-separated list of available models

Example for Docker deployment:
```
LOCAL_BASE_URL=http://host.docker.internal:8000/v1
LOCAL_API_KEY=local-key
LOCAL_AVAILABLE_MODELS=local-model-1
```

Note: When running in Docker, use `host.docker.internal` instead of `localhost` to access services on the host machine.

Sources: [.env.example:72-78]()

## Default Model Configuration

You can specify default models to be used when no specific model is requested.

Configuration variables:
- `DEFAULT_MAIN_MODEL`: Default main model in format `provider/model`
- `DEFAULT_SUB_MODEL`: Default sub model in format `provider/model`

Example:
```
DEFAULT_MAIN_MODEL=zhipuai/glm-4-air
DEFAULT_SUB_MODEL=zhipuai/glm-4-flashx
```

Sources: [.env.example:84-87]()

## Model Configuration Processing

When a model is specified in the format `provider/model`, the system processes it to create a `ModelConfig` object:

```mermaid
graph TD
    ProviderModelString["provider/model string\n(e.g., 'wenxin/ERNIE-Novel-8K')"] --> GetModelConfig["backend_utils.get_model_config_from_provider_model()"]
    
    GetModelConfig --> SplitString["Split into provider and model\nprovider_model.split('/', 1)"]
    SplitString --> FetchConfig["Fetch provider config\nAPI_SETTINGS[provider]"]
    
    FetchConfig --> IsDoubao{"Is provider 'doubao'?"}
    
    IsDoubao -->|Yes| FindEndpointID["Find matching endpoint_id\nprovider_config['endpoint_ids'][model_index]"]
    IsDoubao -->|No| StandardConfig["Use standard config\n{**provider_config, 'model': model}"]
    
    FindEndpointID --> MergeConfig["Merge configs\n{**provider_config, 'model': model, 'endpoint_id': endpoint_id}"]
    
    MergeConfig & StandardConfig --> CleanConfig["Remove lists from config\ndel model_config['available_models']"]
    
    CleanConfig --> CreateModelConfig["Create ModelConfig\nModelConfig(**model_config)"]
    
    CreateModelConfig --> ReturnModelConfig["Return ModelConfig"]
```

Sources: [backend/backend_utils.py:1-22]()

## Advanced Configuration

### API Cost Limits

To prevent unexpected costs, you can set spending limits (requires MongoDB).

Configuration variables:
- `API_HOURLY_LIMIT_RMB`: Maximum hourly spending in RMB
- `API_DAILY_LIMIT_RMB`: Maximum daily spending in RMB
- `API_USD_TO_RMB_RATE`: Exchange rate for USD to RMB

Example:
```
API_HOURLY_LIMIT_RMB=100
API_DAILY_LIMIT_RMB=500
API_USD_TO_RMB_RATE=7
```

Sources: [.env.example:45-52]()

### MongoDB Integration for Caching

MongoDB can be used to cache API responses, reducing costs and speeding up repeated operations.

Configuration variables:
- `ENABLE_MONGODB`: Whether to enable MongoDB integration
- `MONGODB_URI`: MongoDB connection URI
- `MONGODB_DB_NAME`: MongoDB database name
- `ENABLE_MONGODB_CACHE`: Whether to enable API response caching
- `CACHE_REPLAY_SPEED`: How fast to replay cached responses
- `CACHE_REPLAY_MAX_DELAY`: Maximum delay when replaying cached responses

Example:
```
ENABLE_MONGODB=true
MONGODB_URI=mongodb://host.docker.internal:27017/
MONGODB_DB_NAME=llm_api
ENABLE_MONGODB_CACHE=true
CACHE_REPLAY_SPEED=2
CACHE_REPLAY_MAX_DELAY=5
```

Sources: [.env.example:29-42]()

### Threading Configuration

Controls how many parallel operations the system can perform.

Configuration variables:
- `MAX_THREAD_NUM`: Maximum number of threads for generation tasks

Example:
```
MAX_THREAD_NUM=5
```

Note: Increasing thread count will multiply API costs since multiple API calls will be made simultaneously.

Sources: [.env.example:1-3]()

## Configuration Example

Here's a complete `.env` file example with all configuration options:

```
# Thread Configuration
MAX_THREAD_NUM=5

# Server Configuration
FRONTEND_PORT=80
BACKEND_PORT=7869
BACKEND_HOST=0.0.0.0
WORKERS=4
THREADS=2
TIMEOUT=120

# Backend Configuration
MAX_NOVEL_SUMMARY_LENGTH=20000

# MongoDB Configuration
ENABLE_MONGODB=true
MONGODB_URI=mongodb://host.docker.internal:27017/
MONGODB_DB_NAME=llm_api
ENABLE_MONGODB_CACHE=true
CACHE_REPLAY_SPEED=2
CACHE_REPLAY_MAX_DELAY=5

# API Cost Limits
API_HOURLY_LIMIT_RMB=100
API_DAILY_LIMIT_RMB=500
API_USD_TO_RMB_RATE=7

# Wenxin API Settings
WENXIN_AK=your_wenxin_ak
WENXIN_SK=your_wenxin_sk
WENXIN_AVAILABLE_MODELS=ERNIE-Novel-8K,ERNIE-4.0-8K,ERNIE-3.5-8K

# Doubao API Settings
DOUBAO_API_KEY=your_doubao_api_key
DOUBAO_ENDPOINT_IDS=endpoint_id_1,endpoint_id_2
DOUBAO_AVAILABLE_MODELS=doubao-pro-32k,doubao-lite-32k

# GPT API Settings
GPT_BASE_URL=https://api.openai.com/v1
GPT_API_KEY=your_openai_api_key
GPT_AVAILABLE_MODELS=gpt-4o,gpt-4o-mini

# Local Model Settings
LOCAL_BASE_URL=http://host.docker.internal:8000/v1
LOCAL_API_KEY=local-key
LOCAL_AVAILABLE_MODELS=local-model-1

# Zhipuai API Settings
ZHIPUAI_API_KEY=your_zhipuai_api_key
ZHIPUAI_AVAILABLE_MODELS=glm-4-air,glm-4-flashx

# Default Model Settings
DEFAULT_MAIN_MODEL=zhipuai/glm-4-air
DEFAULT_SUB_MODEL=zhipuai/glm-4-flashx
```

Sources: [.env.example:1-88]()

## Usage in Docker Environment

When deploying with Docker, some special considerations apply:

1. Create a `.env` file based on the `.env.example` template
2. For connecting to services on the host machine (like MongoDB or local LLMs), use `host.docker.internal` instead of `localhost`
3. When running the Docker container, include the `--env-file` flag:

```
docker run -p 80:80 --env-file .env --add-host=host.docker.internal:host-gateway -d maoxiaoyuz/long-novel-gpt:latest
```

The `--add-host=host.docker.internal:host-gateway` option is required to enable the container to access services on the host machine.

Sources: [docker_run.sh:1-6]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- core/frontend.py
- frontend/index.html
- prompts/text-plot-examples.yaml

</details>



## Overview

This page documents the user interfaces provided by the Long-Novel-GPT system. The system offers two distinct interfaces for interacting with the novel generation capabilities, each with its own approach to facilitating the creation of long-form narratives.

For information about the backend API that these interfaces communicate with, see [Backend API](#6). For details on LLM integration that powers the generation, see [LLM Integration](#3).

## Interface Architecture

The Long-Novel-GPT system provides two primary user interfaces:

```mermaid
graph TD
    User["User"]
    
    subgraph "User Interfaces"
        GradioUI["Gradio Interface<br>(Python-based)"]
        WebUI["Web Interface<br>(HTML/JS-based)"]
    end
    
    subgraph "Backend Services"
        Backend["call_write/call_accept<br>Backend API"]
        Writers["Novel Writers<br>(Outline/Plot/Draft)"]
        LLM["LLM API Layer"]
    end
    
    User -->|"Interacts with"| GradioUI
    User -->|"Interacts with"| WebUI
    
    GradioUI -->|"Processes requests"| Backend
    WebUI -->|"API calls"| Backend
    
    Backend -->|"Orchestrates"| Writers
    Writers -->|"Generates content via"| LLM
```

Both interfaces support the three-stage novel generation workflow (outline, plot, draft) and provide mechanisms for user feedback and iteration, but with different interaction models and implementation approaches.

Sources: [core/frontend.py:1-434](), [frontend/index.html:1-152]()

## Gradio Interface

The Gradio interface provides a streamlined experience with real-time updates and interactive elements, implemented using the Gradio Python library.

### Components and Layout

```mermaid
graph TD
    subgraph "Gradio Interface Components"
        Idea["idea_textbox<br>Novel Idea Input"]
        Examples["gr.Examples<br>Sample Ideas"]
        ModeBtns["Mode Buttons<br>(outline_btn/chapters_btn/draft_btn)"]
        Progress["progress_md<br>Progress Display"]
        TextContent["text_md<br>Generated Content"]
        PromptPreview["Prompt Preview<br>Accordion"]
        ActionRow["Action Controls Row"]
        SuggestionInput["suggestion_textbox<br>Feedback Input"]
    end
    
    subgraph "Action Controls"
        RewriteBtn["rewrite_all_button<br>Start Writing"]
        SuggestionDD["suggestion_dropdown<br>Suggestion Templates"]
        QuoteCheckbox["quote_checkbox<br>Quote Toggle"]
        ChunkLength["chunk_length_dropdown<br>Window Size"]
        AcceptBtn["accept_button<br>Accept Changes"]
        PauseBtn["pause_button<br>Pause/Continue"]
        StopBtn["stop_button<br>Cancel"]
        FlashBtn["flash_button<br>Refresh UI"]
    end
    
    Idea -->|"Feeds into"| ModeBtns
    Examples -->|"Populates"| Idea
    ModeBtns -->|"Updates"| Progress
    ModeBtns -->|"Updates"| TextContent
    SuggestionDD -->|"Populates"| SuggestionInput
    ActionRow -->|"Contains"| RewriteBtn
    ActionRow -->|"Contains"| SuggestionDD
    ActionRow -->|"Contains"| QuoteCheckbox
    ActionRow -->|"Contains"| ChunkLength
    RewriteBtn -->|"Triggers"| TextContent
    AcceptBtn -->|"Confirms"| TextContent
```

Sources: [core/frontend.py:39-106](), [core/frontend.py:123-134]()

### Key Features

1. **Novel Idea Input**: Text area for entering the initial concept with preset examples
2. **Three-Stage Creation Process**:
   - Outline creation button: Structures the novel
   - Chapters/plot button: Develops detailed chapter contents
   - Draft generation button: Creates full prose text
3. **Interactive Content Display**: 
   - Shows generation progress in real-time
   - Provides access to prompt previews
   - Supports quoting from existing text
4. **Iterative Refinement Tools**:
   - Feedback/suggestion input area
   - Context window size selection
   - Accept/Pause/Cancel controls

Sources: [core/frontend.py:77-93](), [core/frontend.py:184-191]()

### Writer State Management

The Gradio interface maintains a complex state object that tracks the creation process:

```mermaid
graph TD
    subgraph "writer_state Structure"
        WriterState["writer_state<br>(Main State Object)"]
        CurrentW["current_w<br>Active Writer Mode"]
        OutlineW["outline_w<br>Outline Writer Data"]
        ChaptersW["chapters_w<br>Plot Writer Data"]
        DraftW["draft_w<br>Draft Writer Data"]
        ControlFlags["Control Flags<br>(pause/cancel)"]
        PromptHistory["prompt_outputs<br>Prompt History"]
    end
    
    WriterState -->|"Contains"| CurrentW
    WriterState -->|"Contains"| OutlineW
    WriterState -->|"Contains"| ChaptersW
    WriterState -->|"Contains"| DraftW
    WriterState -->|"Contains"| ControlFlags
    WriterState -->|"Contains"| PromptHistory
    
    subgraph "Writer Data Structure"
        XContent["x<br>Input Content"]
        YContent["y<br>Generated Content"]
        ChunkLength["y_chunk_length<br>Window Size"]
        ApplyChunks["apply_chunks<br>Pending Changes"]
    end
    
    OutlineW & ChaptersW & DraftW -->|"Contains"| XContent
    OutlineW & ChaptersW & DraftW -->|"Contains"| YContent
    OutlineW & ChaptersW & DraftW -->|"Contains"| ChunkLength
    OutlineW & ChaptersW & DraftW -->|"Contains"| ApplyChunks
```

This state can be persisted via save/load functionality (when enabled) to allow sessions to be resumed.

Sources: [core/frontend.py:44-76](), [core/frontend.py:53-75]()

### Interaction Flow

The interface handles user interactions through a series of event handlers:

1. **Initialization Flow**:
   - `on_init_outline()`: Sets up initial writer state when creating a new outline
   - `init_chapters_w()`: Prepares for chapter/plot creation
   - `init_draft_w()`: Prepares for draft generation

2. **Generation Flow**:
   - `_on_write_all()`: Main function that handles content generation
   - `on_auto_write_all()`: Automated generation handler
   - `on_write_all()`: Handles manual generation with user suggestions

3. **Review Flow**:
   - `on_accept_write()`: Processes acceptance of generated content
   - `on_copy_handle()`: Manages text selection for quotes
   - `toggle_pause()`: Controls pausing of generation

4. **UI Update Flow**:
   - `flash_interface()`: Updates all UI elements based on writer state
   - `on_select_suggestion()`: Updates suggestion text when template selected

Sources: [core/frontend.py:279-424]()

## Web Interface

The web interface provides a more traditional web application experience with focus on content editing and visualization.

### Structure and Components

```mermaid
graph TD
    subgraph "Web Interface Components"
        Header["Header<br>Title & Description"]
        ModeSelection["mode-tabs<br>Navigation Tabs"]
        ChapterSelection["chapter-selection<br>Chapter Dropdown"]
        PromptSection["prompt-section<br>Input Controls"]
        GuideSection["guide-section<br>User Instructions"]
        ExamplesSection["examples-section<br>Sample Ideas"]
        ContentSection["content-section<br>Main Editing Area"]
    end
    
    subgraph "Prompt Section Details"
        ActionBtn["action-btn<br>Start Creation"]
        ShowPromptBtn["show-prompt-btn<br>View Prompt"]
        BatchActions["batch-actions<br>Bulk Operations"]
        DropdownGroup["dropdown-group<br>Selection Controls"]
        PromptInput["prompt-input<br>Text Area"]
    end
    
    subgraph "Content Section Details"
        ColumnHeaders["column-headers<br>Section Labels"]
        LeftColumn["left-header<br>Input Column"]
        RightColumn["right-header<br>Output Column"]
        ChunkContainer["chunkContainer<br>Content Blocks"]
    end
    
    Header --> ModeSelection
    ModeSelection -->|"Controls visibility of"| ContentSection
    ChapterSelection -->|"Filters"| ContentSection
    PromptSection -->|"Controls"| ContentSection
    
    PromptSection --> ActionBtn
    PromptSection --> ShowPromptBtn
    PromptSection --> BatchActions
    PromptSection --> DropdownGroup
    PromptSection --> PromptInput
    
    ContentSection --> ColumnHeaders
    ColumnHeaders --> LeftColumn
    ColumnHeaders --> RightColumn
    ContentSection --> ChunkContainer
```

Sources: [frontend/index.html:1-152]()

### Key Features

1. **Mode-based Navigation**:
   - Tab interface for switching between workflow stages
   - Chapter selection for navigating novel sections

2. **Prompt Controls**:
   - Action button to start generation
   - Template selection dropdown
   - Context window size selector
   - Batch operation buttons for bulk editing

3. **Content Visualization**:
   - Two-column layout showing input and output
   - Chunk-based content display
   - Copy functionality for exporting content

4. **User Guidance**:
   - Collapsible guide with usage instructions
   - Example creative prompts

Sources: [frontend/index.html:24-57](), [frontend/index.html:58-84](), [frontend/index.html:129-146]()

### Content Editing Model

The web interface uses a chunk-based editing model that divides novel content into manageable sections:

```mermaid
sequenceDiagram
    participant User
    participant ModeTab as "Mode Tabs"
    participant ChapterSelect as "Chapter Select"
    participant PromptControls as "Prompt Controls"
    participant ChunkDisplay as "Chunk Container"
    participant Backend as "Backend API"
    
    User->>ModeTab: Select mode (outline/plot/draft)
    ModeTab->>ChunkDisplay: Update display format
    User->>ChapterSelect: Select chapter to edit
    ChapterSelect->>ChunkDisplay: Load chapter content
    
    User->>ChunkDisplay: Select content chunk(s)
    ChunkDisplay->>User: Highlight selected chunks
    User->>PromptControls: Enter feedback/suggestion
    User->>PromptControls: Click "Start Creation"
    
    PromptControls->>Backend: Send generation request
    Backend->>ChunkDisplay: Return updated content
    ChunkDisplay->>User: Show pending changes
    User->>PromptControls: Click "Accept" button
    PromptControls->>Backend: Confirm changes
    Backend->>ChunkDisplay: Apply final content
    ChunkDisplay->>User: Display updated text
```

The interface allows for:
- Selection of individual or multiple chunks
- Targeted generation for specific sections
- Batch operations on selected chunks
- Progressive refinement of content

Sources: [frontend/index.html:58-84](), [frontend/index.html:129-146]()

## Common Interface Patterns

Despite their implementation differences, both interfaces share common patterns that reflect the core workflow of Long-Novel-GPT:

### Three-Stage Novel Generation

Both interfaces implement the same progression through novel creation stages:

| Stage | Purpose | Input | Output |
|-------|---------|-------|--------|
| Outline | Define structure | Novel idea | Chapter list and summaries |
| Plot | Develop narrative | Outline | Detailed plot for each chapter |
| Draft | Generate prose | Plot elements | Full narrative text |

### Chunk-Based Processing

Both interfaces divide text into manageable chunks to:
- Maintain context within LLM token limits
- Enable selective regeneration
- Allow focused user feedback
- Support incremental acceptance

### Suggestion-Based Iteration

Both interfaces allow users to guide generation through:
- Template-based suggestions
- Custom feedback prompts
- Content quoting and references

### Progressive Visualization

Both interfaces display:
- Current stage of the novel creation process
- Generation progress in real-time
- Pending changes before acceptance
- Accepted versus draft content

Sources: [core/frontend.py:185-205](), [frontend/index.html:24-39]()

## Implementation Details

### Gradio Interface Implementation

The Gradio interface is implemented in Python using:
- `gradio` library for UI components
- Event handlers for user interactions
- State management for session persistence
- Streaming updates for real-time feedback

Key functions that coordinate the UI include:
- `flash_interface()`: Updates UI elements based on writer state
- `_on_write_all()`: Core function for content generation
- `on_accept_write()`: Processes acceptance of changes
- `process_writer_to_backend()`: Prepares data for backend API

Sources: [core/frontend.py:193-251](), [core/frontend.py:279-386]()

### Web Interface Implementation

The web interface uses:
- HTML/CSS for structure and styling
- JavaScript modules for dynamic behavior
- Browser DOM for real-time updates
- Fetch API for backend communication

Key JavaScript modules include:
- `content_section.js`: Manages content display and editing
- `prompt_section.js`: Handles prompt input and processing
- `chat_messages.js`: Displays message interactions

Sources: [frontend/index.html:148-151]()

## Summary

The Long-Novel-GPT system provides two complementary user interfaces:

1. **Gradio Interface**: A Python-based, real-time interface with integrated state management, ideal for quick iterations and seamless feedback loops.

2. **Web Interface**: A traditional web application with a more structured editing approach, supporting detailed visualization and precise content manipulation.

Both interfaces implement the core novel generation workflow while offering different interaction models to accommodate various user preferences and use cases.

---

# Page: Gradio Interface

# Gradio Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- core/frontend.py
- prompts/text-plot-examples.yaml

</details>



The Gradio Interface is the primary user interaction layer for Long-Novel-GPT, providing a web-based UI for generating long-form novels through a structured, step-by-step approach. This page covers the implementation, functionality, and technical aspects of the Gradio interface used in the system.

For information about the web interface implementation, see [Web Interface](#4.2).

## Overview

The Gradio interface enables users to create novels through a three-stage process: outline creation, plot development, and draft writing. It abstracts the complexity of the underlying LLM-based novel generation pipeline while providing powerful controls for guiding and refining the generation process.

```mermaid
graph TD
    User["User"] -->|"Interacts with"| GradioUI["Gradio Web UI"]
    GradioUI -->|"Sends requests"| CallbackFuncs["Callback Functions"]
    CallbackFuncs -->|"Processes inputs"| WriterState["Writer State"]
    CallbackFuncs -->|"Calls"| Backend["Backend API"]
    Backend -->|"Returns"| ResponseData["Response Data"]
    ResponseData -->|"Updates"| WriterState
    WriterState -->|"Renders to"| GradioUI
    
    subgraph "UI Components"
        IdeaInput["Idea Input"] 
        OutlineBtn["Outline Button"]
        ChaptersBtn["Chapters Button"]
        DraftBtn["Draft Button"]
        ProgressDisplay["Progress Display"]
        TextDisplay["Text Display"]
        PromptPreview["Prompt Preview"]
        SuggestionDropdown["Suggestion Dropdown"]
    end
    
    subgraph "Writer State Management"
        OutlineWriter["outline_w"]
        ChaptersWriter["chapters_w"]
        DraftWriter["draft_w"]
        CurrentWriter["current_w"]
    end
    
    GradioUI --- IdeaInput & OutlineBtn & ChaptersBtn & DraftBtn & ProgressDisplay & TextDisplay & PromptPreview & SuggestionDropdown
    WriterState --- OutlineWriter & ChaptersWriter & DraftWriter & CurrentWriter
```

Sources: [core/frontend.py:38-44](), [core/frontend.py:77-91]()

## Key Components and Architecture

### Writer State Management

The system maintains a centralized writer state that tracks the entire novel creation process:

| Component | Description |
|-----------|-------------|
| `writer_state` | Gradio state component that holds all writing data |
| `current_w` | Pointer to current active writer type (outline_w, chapters_w, or draft_w) |
| Writer objects | Contains input (`x`), output (`y`), processing chunks, and state flags |
| `setting_state` | Configuration for LLM interactions and generation parameters |

The writer state initialization is handled by:
- `init_writer()` - Creates the initial writer state structure
- `init_chapters_w()` - Prepares the state for plot development
- `init_draft_w()` - Prepares the state for draft writing

Sources: [core/frontend.py:44](), [core/frontend.py:354-362](), [core/frontend.py:365-366]()

### User Interface Layout

The Gradio interface is organized into several functional sections:

```mermaid
flowchart TD
    UI["Gradio Interface"] --> TitleSection["Title & Usage Guide"]
    UI --> IdeaSection["Idea Input & Examples"]
    UI --> StageButtons["Creation Stage Buttons"]
    UI --> ContentDisplay["Content Display Area"]
    UI --> FeedbackSection["Feedback & Suggestion Controls"]
    UI --> ActionButtons["Action Buttons"]
    UI --> SettingSection["Settings Panel"]
    
    IdeaSection --> IdeaTextbox["idea_textbox"]
    IdeaSection --> Examples["Examples from YAML"]
    
    StageButtons --> OutlineBtn["outline_btn"]
    StageButtons --> ChaptersBtn["chapters_btn"]
    StageButtons --> DraftBtn["draft_btn"]
    
    ContentDisplay --> ProgressMd["progress_md"]
    ContentDisplay --> TextMd["text_md"]
    ContentDisplay --> PromptPreview["Prompt Preview Accordion"]
    
    FeedbackSection --> RewriteBtn["rewrite_all_button"]
    FeedbackSection --> SuggestionDropdown["suggestion_dropdown"]
    FeedbackSection --> QuoteCheckbox["quote_checkbox"]
    FeedbackSection --> ChunkSizeSelector["chunk_length_dropdown"]
    
    ActionButtons --> AcceptBtn["accept_button"]
    ActionButtons --> PauseBtn["pause_button"]
    ActionButtons --> StopBtn["stop_button"]
    ActionButtons --> FlashBtn["flash_button"]
```

Sources: [core/frontend.py:38-130](), [core/frontend.py:184-191]()

## Generation Workflow

The novel generation process follows a structured workflow through the three main stages:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Gradio UI"
    participant State as "Writer State"
    participant Backend

    User->>UI: Enter novel idea
    User->>UI: Click "Create Outline"
    UI->>State: Initialize outline writer
    UI->>Backend: Request outline generation
    Backend-->>State: Return outline
    State-->>UI: Update display
    Note over User,UI: Outline stage complete
    
    User->>UI: Click "Create Plot"
    UI->>State: Initialize plot writer with outline
    UI->>Backend: Request plot development
    Backend-->>State: Return plot
    State-->>UI: Update display
    Note over User,UI: Plot stage complete
    
    User->>UI: Click "Create Draft"
    UI->>State: Initialize draft writer with plot
    UI->>Backend: Request draft generation
    Backend-->>State: Return draft
    State-->>UI: Update display
    Note over User,UI: Draft stage complete
    
    User->>UI: Enter feedback/suggestion
    User->>UI: Click "Start Creation"
    UI->>Backend: Send feedback with content
    Backend-->>UI: Stream generation results
    UI-->>User: Display updated content
    
    User->>UI: Click "Accept"
    UI->>Backend: Request to accept changes
    Backend-->>State: Apply changes
    State-->>UI: Update display
```

Sources: [core/frontend.py:271-276](), [core/frontend.py:364-366](), [core/frontend.py:379-394](), [core/frontend.py:397-409]()

## Key Features

### Chunked Content Processing

The system processes large text in manageable chunks:

- Variable chunk sizes selectable through the UI
- Chunks are processed individually and then combined
- Allows efficient handling of long-form content

The chunk system is controlled via:
- `chunk_length_dropdown` - UI control for selecting chunk size
- `on_chunk_length_change()` - Handler for updating chunk size
- Writer objects maintain chunk management state

Sources: [core/frontend.py:127-129](), [core/frontend.py:145-150]()

### Suggestion System

The interface provides a robust suggestion mechanism for guiding generation:

- Predefined suggestions loaded from YAML files
- Custom user feedback entry
- Dropdown for quick selection of common suggestions

Implementation includes:
- `suggestion_dropdown` - Component for selecting predefined suggestions
- `suggestion_textbox` - Text input for custom feedback
- `on_select_suggestion()` - Handler for processing suggestion selection

Sources: [core/frontend.py:125-126](), [core/frontend.py:185](), [core/frontend.py:368-380]()

### Prompt Preview

Users can preview the actual prompts sent to the LLM:

- Accordion interface reveals message exchanges
- Toggle option to pause after LLM responses
- Provides transparency into the generation process

The prompt preview system uses:
- `create_prompt_preview()` - Renders the prompt preview section
- `pause_on_prompt_finished_checkbox` - Controls pausing behavior
- `on_pause_on_prompt_finished()` - Handler for toggle events

Sources: [core/frontend.py:94-121]()

### Quote System

A specialized quote system allows referencing existing text:

- Copy-based selection of text to quote
- Auto-location of quoted text in document
- Provides context for targeted generation

Key components:
- `quote_checkbox` - Enables quote functionality
- `on_copy_handle()` - Processes copied text for quoting
- `match_quote_text()` - Locates quoted text in content

Sources: [core/frontend.py:130-143](), [core/frontend.py:152-182]()

## Backend Integration

The interface connects to the backend system through several key functions:

| Function | Purpose |
|----------|---------|
| `call_write()` | Initiates content generation |
| `call_accept()` | Confirms and applies generated changes |
| `process_writer_to_backend()` | Prepares state for backend processing |
| `process_writer_from_backend()` | Updates state with backend response |
| `_on_write_all()` | Core generation function with streaming updates |

The communication flow uses a generator pattern for streaming results:

```python
@cancellable
def _on_write_all(writer, setting, auto_write=False, suggestion=None):
    # Prepare state and call backend
    generator = call_write(process_writer_to_backend(writer), setting, auto_write, suggestion)
    
    # Stream results with updates
    while True:
        try:
            result = next(generator)
            # Process different types of messages
            # Update UI
            yield updated_text, updated_state
        except StopIteration as e:
            # Process final state
            yield final_text, final_state
            return
```

Sources: [core/frontend.py:279-336]()

## UI Reactivity and Event Handling

The interface uses Gradio's event system to coordinate complex interactions:

| Event | Action |
|-------|--------|
| Click on creation buttons | Initialize appropriate writer and start generation |
| Click on "Start Creation" | Process feedback and generate content |
| Click on "Accept" | Apply changes to the document |
| Click on "Pause" | Toggle pause state during generation |
| Click on "Cancel" | Stop current generation process |
| Click on "Flash" | Refresh UI components based on current state |

The `flash_interface()` function is central to maintaining UI consistency by updating component states based on the current writer state:

```python
def flash_interface(writer):
    current_w_name = writer['current_w']
    # Update button states, dropdown values, etc.
    # based on current writer state
    return (updated_components)
```

Sources: [core/frontend.py:193-251](), [core/frontend.py:271-276]()

## State Persistence

The interface provides functionality to save and load state:

- Save current state to JSON file
- Load previously saved state
- Preserves both writer content and settings

Implementation:
- `save_states()` - Serializes state to JSON
- `load_states()` - Deserializes from JSON
- Configuration flag `RENDER_SAVE_LOAD_BTN` controls visibility

Sources: [core/frontend.py:47-75]()

## Implementation Details

The Gradio interface is implemented as a `gr.Blocks` instance with a modular structure:

```python
with gr.Blocks(head=enable_copy_js) as demo:
    # Title and usage guide
    gr.HTML(title)
    with gr.Accordion("使用指南"):
        gr.Markdown(info)
    
    # State management
    writer_state = gr.State(init_writer('', check_empty=False))
    setting_state = gr.State(new_setting())
    
    # UI components (input, buttons, display, etc.)
    
    # Event handlers
    
    # Render functions
```

The interface is launched with:
```python
demo.queue()
demo.launch(server_name="0.0.0.0", server_port=7860)
```

Sources: [core/frontend.py:39-430](), [core/frontend.py:431-433]()

## Integration with Larger System

The Gradio interface sits within the overall Long-Novel-GPT architecture:

- Integrates with the prompt processing system
- Communicates with the novel writers (outline, plot, draft)
- Interfaces with LLM APIs through the backend
- Provides the primary user interaction layer

Future considerations:
- Automatic mode for generation (currently disabled)
- Key point node saving during generation (noted for future versions)

Sources: [core/frontend.py:16-27](), [core/frontend.py:89](), [core/frontend.py:312-313]()

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/index.html
- frontend/js/chat_messages.js
- frontend/js/content_section.js
- frontend/styles/chat_messages.css

</details>



This document describes the web-based user interface for Long-Novel-GPT, detailing its components, interaction patterns, and technical implementation. The web interface enables users to interact with the novel generation system through a structured, intuitive UI that supports the full novel writing workflow. For information about the Gradio-based alternative interface, see [Gradio Interface](#4.1).

## Interface Overview

The Long-Novel-GPT web interface provides a comprehensive environment for novel creation, following the system's staged approach to novel generation (outline, plot, and draft). It features content selection, AI-assisted writing, and revision capabilities.

```mermaid
graph TD
    subgraph "Web Interface Components"
        Header["Header Section"]
        ModeTabs["Mode Selection Tabs"]
        ChapterSelect["Chapter Selection"]
        PromptSection["Prompt Section"]
        ContentEditor["Content Editor"]
        GuideSection["Usage Guide"]
        ExampleSection["Examples Section"]
        ChatMessageModal["ChatMessages Modal"]
    end

    User --> Header
    User --> ModeTabs
    User --> ChapterSelect
    User --> PromptSection
    User --> ContentEditor
    
    ModeTabs -->|"Changes active mode"| ContentEditor
    PromptSection -->|"Sends generation request"| Backend["Backend API"]
    Backend -->|"Returns stream updates"| ContentEditor
    PromptSection -->|"Show prompt visualization"| ChatMessageModal
    GuideSection -->|"Provides usage instructions"| User
    ExampleSection -->|"Shows example prompts"| User
```

Sources: [frontend/index.html:18-147]()

## UI Components

### Mode and Chapter Selection

The interface provides tabs for different stages of novel creation:

- **Novel Selection**: Manage and select existing novels
- **Outline Creation**: Develop chapter structure and overall outline
- **Plot Development**: Expand outline into detailed plot points
- **Draft Writing**: Generate the full text content for chapters
- **Settings**: Configure system parameters and model selection

Chapter selection allows users to navigate between different chapters of the novel being created.

Sources: [frontend/index.html:24-57]()

### Prompt and Action Section

This section contains:

1. **Action Button**: Initiates or cancels the content generation process
2. **Show Prompt Button**: Displays the actual prompt sent to LLMs
3. **Batch Actions**: Accept or reject all generated content at once
4. **Dropdown Selectors**: Choose creation mode and context window size
5. **Prompt Input**: Text area for custom user prompts

```mermaid
sequenceDiagram
    participant User
    participant PromptSection as "Prompt Section"
    participant ActionButton as "Action Button"
    participant ContentEditor as "Content Editor"
    participant Backend as "Backend API"
    participant ChatModal as "Chat Messages Modal"

    User->>PromptSection: Enter custom prompt
    User->>ActionButton: Click "开始创作" (Start Creation)
    ActionButton->>ContentEditor: Mark selected chunks
    ActionButton->>Backend: Send writing request
    Backend-->>ContentEditor: Stream content updates
    ContentEditor-->>User: Display generated content
    User->>ActionButton: Accept/Reject changes
    
    alt View Prompt Flow
        User->>PromptSection: Click "查看Prompt" (Show Prompt)
        PromptSection->>Backend: Request prompt with isViewingPrompt=true
        Backend-->>ChatModal: Return prompt messages
        ChatModal-->>User: Display prompt structure
    end
```

Sources: [frontend/index.html:58-84](), [frontend/js/content_section.js:65-76](), [frontend/js/content_section.js:434-441]()

### Content Editing Area

The main editing environment consists of:

1. **Chunk Container**: Holds content chunks with X and Y inputs
2. **Selection System**: Allows selecting chunks for AI processing
3. **Revision System**: Shows generated content for review with accept/reject options

Content is managed as "chunks" - discrete sections of text that can be individually selected and processed. Each chunk contains:
- X input (left panel): Typically contains context or outline information
- Y input (right panel): Contains the actual content being generated

Sources: [frontend/index.html:129-146](), [frontend/js/content_section.js:16-63]()

## Interaction Patterns

### Content Selection and Generation

The system supports several selection methods:
- Single-click: Select individual chunk
- Ctrl+click: Multi-select non-consecutive chunks
- Shift+click: Select a range of chunks

The generation process follows these steps:
1. User selects content chunks
2. User enters optional custom prompt
3. User clicks "开始创作" (Start Creation)
4. System sends request to backend API
5. Content is generated and streamed back to the interface
6. User reviews and accepts/rejects changes

Sources: [frontend/js/content_section.js:16-63](), [frontend/js/content_section.js:201-317]()

### AI Content Generation and Streaming

```mermaid
flowchart TD
    Start["Begin Content Generation"] --> PrepData["Prepare Request Data"]
    PrepData --> CheckMode{"Check Writer Mode"}
    CheckMode -->|"outline/plot/draft"| BuildRequest["Build Request Object"]
    BuildRequest --> StreamRequest["Send Streaming Request to API"]
    
    StreamRequest --> ProcessStream["Process Stream Response"]
    ProcessStream --> IsPromptView{"Is Viewing Prompt?"}
    
    IsPromptView -->|"Yes"| ShowPrompt["Show Prompt in ChatMessages Modal"]
    IsPromptView -->|"No"| UpdateUI["Update Content UI"]
    
    UpdateUI --> IsDone{"Generation Complete?"}
    IsDone -->|"No"| ProcessStream
    IsDone -->|"Yes"| ShowActions["Show Revision Actions"]
    
    ShowActions --> End["End Generation Process"]
    ShowPrompt --> End
```

The interface supports real-time streaming of AI-generated content, allowing users to see the generation process as it happens. The backend sends incremental updates which are rendered in the UI.

Sources: [frontend/js/content_section.js:80-199]()

## ChatMessages System

The interface includes a modal-based system for displaying prompt messages sent to the LLM. This visualization helps users understand how the system communicates with the AI model.

### Chat Messages Modal

- Displays messages with role-based styling (system, user, assistant)
- Supports copying messages to clipboard
- Presents formatted, pre-wrapped text content
- Shows the exact prompt structure used by the system

```mermaid
classDiagram
    class ChatMessagesUI {
        -modal: HTMLElement
        -messageContainer: HTMLElement
        +constructor()
        +createModal()
        +setupEventListeners()
        +copyMessages()
        +show(messages)
        +hide()
    }
    
    class Message {
        +role: string
        +content: string
    }
    
    ChatMessagesUI --> Message : displays
```

Sources: [frontend/js/chat_messages.js:7-83](), [frontend/styles/chat_messages.css:1-125]()

## Technical Implementation

### Content Chunk Management

The interface manages content through a chunk-based system:

1. **Chunk Creation**: Dynamic creation and deletion of content chunks
2. **Chunk Selection**: Tracking selected chunks for processing
3. **Revision Handling**: Managing the display and application of AI-generated revisions

```mermaid
sequenceDiagram
    participant User
    participant ContentSection as "Content Section"
    participant Backend as "Backend API"
    
    User->>ContentSection: Select chunks
    User->>ContentSection: Click "Start Creation"
    
    ContentSection->>ContentSection: Store original content
    ContentSection->>ContentSection: Mark chunks as "writing"
    ContentSection->>Backend: Request AI writing with chunks data
    
    Backend-->>ContentSection: Stream response with generated content
    ContentSection->>ContentSection: Update chunks with new content
    ContentSection->>ContentSection: Show revision actions
    
    User->>ContentSection: Accept/Reject changes
    ContentSection->>ContentSection: Apply accepted changes
    ContentSection->>ContentSection: Reset writing state
```

The interface uses a streaming approach to handle large responses from the backend, processing data as it arrives to provide a responsive user experience.

Sources: [frontend/js/content_section.js:201-317](), [frontend/js/content_section.js:80-199]()

### API Integration

The web interface communicates with the backend API through fetch requests:

1. **Writing Requests**: Send chunk data and prompt to the `/write` endpoint
2. **Streaming Responses**: Process server-sent events for real-time updates
3. **Cost Tracking**: Display API usage and cost information in a bottom bar

Request data includes:
- Writer mode (outline, plot, draft)
- Content chunks
- Chunk span (selection range)
- Prompt content
- Window size parameters
- Model configuration

Sources: [frontend/js/content_section.js:80-199]()

## Usage Guide and Examples

The interface includes built-in documentation:

1. **Usage Guide**: Provides keyboard shortcuts and usage tips
2. **Examples Section**: Shows sample prompts and workflows
3. **Tooltips**: Offers context-sensitive help throughout the interface

These sections help users understand how to effectively use the system for novel generation.

Sources: [frontend/index.html:85-128]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- backend/app.py
- backend/healthcheck.py
- docker_run.sh
- readme.md

</details>



This document provides instructions for deploying the Long-Novel-GPT system using Docker, including configuration options, environment setup, and troubleshooting. For information about the system architecture and components, see [Architecture](#2).

## Overview

Long-Novel-GPT can be deployed using Docker, making it easy to set up and run on any system that supports Docker. The deployment uses environment variables for configuration, and the system can be configured to use various LLM providers or local LLM services.

### Deployment Architecture

```mermaid
flowchart TB
    subgraph "Docker Container"
        Frontend["Frontend Service\n(Port 80)"]
        Backend["Backend Service\n(Port 7869)"]
        HealthCheck["Health Check Service"]
    end
    
    EnvFile[".env Configuration File"]
    User["End User"]
    
    subgraph "LLM Services"
        OpenAI["OpenAI API"]
        Wenxin["Baidu Wenxin API"]
        Zhipu["ZhipuAI API"]
        Doubao["Doubao API"]
        LocalLLM["Local LLM Service"]
    end
    
    EnvFile -->|"Configuration"| Frontend
    EnvFile -->|"Configuration"| Backend
    User -->|"HTTP Requests"| Frontend
    Frontend -->|"API Calls\n(Port 7869)"| Backend
    Backend -->|"API Calls"| OpenAI & Wenxin & Zhipu & Doubao & LocalLLM
    HealthCheck -->|"Health Checks"| Backend
    
    classDef container fill:#f9f9f9,stroke:#333
    class "Docker Container" container
```

Sources: [readme.md:70-86](), [.env.example:6-16](), [backend/app.py:29-30]()

## Prerequisites

Before deploying Long-Novel-GPT, ensure you have:

1. Docker installed on your system
2. API keys for at least one LLM provider (OpenAI, Baidu Wenxin, ZhipuAI, or Doubao)
3. Sufficient disk space for the Docker image (~1GB)
4. Port 80 available (or another port that you can configure)

Sources: [readme.md:70-86]()

## Deployment Steps

### 1. Pull the Docker Image

```bash
docker pull maoxiaoyuz/long-novel-gpt:latest
```

Sources: [readme.md:74-76]()

### 2. Configure Environment Variables

1. Download the `.env.example` file from the repository or copy it from another location
2. Rename it to `.env`
3. Edit the file to configure your deployment settings, including:
   - Thread settings
   - Server configuration
   - API keys for LLM providers
   - Default models

Example of minimal required configuration:

```
# Thread Configuration
MAX_THREAD_NUM=5

# Server Configuration
FRONTEND_PORT=80
BACKEND_PORT=7869
BACKEND_HOST=0.0.0.0
WORKERS=4
THREADS=2
TIMEOUT=120

# At least one LLM provider configuration
# For example, OpenAI:
GPT_BASE_URL=https://api.openai.com/v1
GPT_API_KEY=your_openai_api_key
GPT_AVAILABLE_MODELS=gpt-4o,gpt-4o-mini

# Default Model Settings
DEFAULT_MAIN_MODEL=gpt/gpt-4o
DEFAULT_SUB_MODEL=gpt/gpt-4o-mini
```

Sources: [.env.example:1-88](), [readme.md:78-81]()

### 3. Run the Docker Container

```bash
docker run -p 80:80 --env-file .env -d maoxiaoyuz/long-novel-gpt:latest
```

If you need to change the port mapping (e.g., to use port 8080 instead of 80):

```bash
docker run -p 8080:80 --env-file .env -d maoxiaoyuz/long-novel-gpt:latest
```

Sources: [readme.md:82-84](), [docker_run.sh:6]()

### 4. Access the Application

After deploying, access the Long-Novel-GPT interface by navigating to:

- If deployed locally: `http://localhost` or `http://localhost:PORT` (if you changed the port)
- If deployed on a server: `http://SERVER_IP` or `http://SERVER_IP:PORT`

Sources: [readme.md:86]()

## Deployment Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant Docker as "Docker"
    participant Container as "Long-Novel-GPT Container"
    participant LLM as "LLM Service"
    
    User->>Docker: Pull docker image
    Docker-->>User: Image downloaded
    
    User->>User: Configure .env file
    
    User->>Docker: Run container with .env
    Docker->>Container: Start with env variables
    Container->>Container: Initialize Frontend (Port 80)
    Container->>Container: Initialize Backend (Port 7869)
    Container->>Container: Setup health check service
    
    Container-->>User: Service available
    
    User->>Container: Access web interface
    Container->>LLM: Make API calls
    LLM-->>Container: Return responses
    Container-->>User: Display results
```

Sources: [readme.md:70-86](), [backend/app.py:340](), [backend/healthcheck.py:8-21]()

## Using Local LLM Services

Long-Novel-GPT can connect to locally running LLM services (e.g., llama.cpp, text-generation-webui) by following these special steps:

1. Add the `--add-host` flag to the Docker command:

```bash
docker run -p 80:80 --env-file .env --add-host=host.docker.internal:host-gateway -d maoxiaoyuz/long-novel-gpt:latest
```

2. Configure the `.env` file to use the local service:

```
# Local Model Settings
LOCAL_BASE_URL=http://host.docker.internal:YOUR_PORT/v1
LOCAL_API_KEY=your_local_api_key
LOCAL_AVAILABLE_MODELS=your_local_model_name

# Set as default model if desired
DEFAULT_MAIN_MODEL=local/your_local_model_name
DEFAULT_SUB_MODEL=local/your_local_model_name
```

**Important**: Replace `localhost` or `127.0.0.1` with `host.docker.internal` in the `LOCAL_BASE_URL`.

Sources: [readme.md:93-110](), [.env.example:72-78]()

## Configuration Options

The `.env` file supports numerous configuration options. Here are the key sections:

### Thread Configuration

```
MAX_THREAD_NUM=5
```

Controls the maximum number of parallel threads for content generation. Higher values increase speed but also increase API costs.

### Server Configuration

```
FRONTEND_PORT=80
BACKEND_PORT=7869
BACKEND_HOST=0.0.0.0
WORKERS=4
THREADS=2
TIMEOUT=120
```

- `FRONTEND_PORT`: Port for web interface
- `BACKEND_PORT`: Port for backend API
- `BACKEND_HOST`: Host address for backend API
- `WORKERS`: Number of Gunicorn worker processes
- `THREADS`: Threads per worker process
- `TIMEOUT`: Request timeout in seconds

### MongoDB Configuration (Optional)

```
ENABLE_MONGODB=false
MONGODB_URI=mongodb://host.docker.internal:27017/
MONGODB_DB_NAME=llm_api
ENABLE_MONGODB_CACHE=true
CACHE_REPLAY_SPEED=2
CACHE_REPLAY_MAX_DELAY=5
```

Optional MongoDB integration for caching API responses.

### API Cost Limits

```
API_HOURLY_LIMIT_RMB=100
API_DAILY_LIMIT_RMB=500
API_USD_TO_RMB_RATE=7
```

Limits for API spending (requires MongoDB).

### LLM Provider Configurations

The `.env` file includes sections for configuring various LLM providers:

1. Wenxin API (Baidu)
2. Doubao API
3. GPT API (OpenAI)
4. Local Model
5. ZhipuAI API

For each provider, you need to configure:
- API keys
- Base URLs (when applicable)
- Available models

### Default Model Settings

```
DEFAULT_MAIN_MODEL=zhipuai/glm-4-air
DEFAULT_SUB_MODEL=zhipuai/glm-4-flashx
```

Specifies the default models to use for main and secondary tasks.

Sources: [.env.example:1-88]()

## Configuration Object Model

```mermaid
classDiagram
    class "EnvironmentConfiguration" {
        +ThreadConfig threadConfig
        +ServerConfig serverConfig
        +MongoDBConfig mongoDBConfig
        +APILimitConfig apiLimitConfig
        +LLMProviderConfigs llmProviders
        +DefaultModelConfig defaultModels
    }

    class "ThreadConfig" {
        +int MAX_THREAD_NUM
    }

    class "ServerConfig" {
        +int FRONTEND_PORT
        +int BACKEND_PORT
        +string BACKEND_HOST
        +int WORKERS
        +int THREADS
        +int TIMEOUT
    }

    class "MongoDBConfig" {
        +bool ENABLE_MONGODB
        +string MONGODB_URI
        +string MONGODB_DB_NAME
        +bool ENABLE_MONGODB_CACHE
        +int CACHE_REPLAY_SPEED
        +int CACHE_REPLAY_MAX_DELAY
    }

    class "APILimitConfig" {
        +int API_HOURLY_LIMIT_RMB
        +int API_DAILY_LIMIT_RMB
        +float API_USD_TO_RMB_RATE
    }

    class "LLMProviderConfigs" {
        +WenxinConfig wenxin
        +DoubaoConfig doubao
        +GPTConfig gpt
        +LocalConfig local
        +ZhipuAIConfig zhipuai
    }

    class "DefaultModelConfig" {
        +string DEFAULT_MAIN_MODEL
        +string DEFAULT_SUB_MODEL
    }

    "EnvironmentConfiguration" -- "ThreadConfig"
    "EnvironmentConfiguration" -- "ServerConfig"
    "EnvironmentConfiguration" -- "MongoDBConfig"
    "EnvironmentConfiguration" -- "APILimitConfig"
    "EnvironmentConfiguration" -- "LLMProviderConfigs"
    "EnvironmentConfiguration" -- "DefaultModelConfig"
```

Sources: [.env.example:1-88]()

## Health Checking

The Long-Novel-GPT container includes a health check system that verifies the backend service is running properly. This service periodically sends a GET request to the `/health` endpoint and checks for a 200 status response.

```mermaid
flowchart LR
    HealthCheck["healthcheck.py"] -->|"GET /health"| BackendService["Backend Service\n(app.py)"]
    BackendService -->|"200 OK\n{status: healthy, timestamp: ...}"| HealthCheck
    HealthCheck -->|"Exit Code 0\n(Success)"| Docker["Docker Health Status"]
    HealthCheck -->|"Exit Code 1\n(Failure)"| Docker
```

Sources: [backend/healthcheck.py:8-21](), [backend/app.py:34-39]()

## Troubleshooting

### Container Won't Start

1. Check if the required ports are available:
   ```bash
   netstat -tuln | grep 80
   ```

2. Verify your `.env` file is properly formatted with no syntax errors

3. Check Docker logs:
   ```bash
   docker logs [container_id]
   ```

### API Connection Issues

1. Verify your API keys in the `.env` file
2. Check network connectivity to the API providers
3. If using local LLMs, ensure you've added the `--add-host` flag and used `host.docker.internal` instead of `localhost`

### Environment Changes Not Taking Effect

If you modify the `.env` file after starting the container, you must restart the container for changes to take effect:

```bash
docker stop [container_id]
docker run -p 80:80 --env-file .env -d maoxiaoyuz/long-novel-gpt:latest
```

Sources: [readme.md:84-86]()

## Memory and Resource Requirements

The Long-Novel-GPT container requires:

- Minimum 2GB RAM
- At least 1GB disk space
- The resource usage will increase with:
  - Higher `MAX_THREAD_NUM` values
  - More concurrent users
  - Larger content generation tasks

Sources: [.env.example:1-3](), [backend/app.py:41-65]()

## System Service Integration

For running Long-Novel-GPT as a system service, you can create a systemd service unit file:

```
[Unit]
Description=Long-Novel-GPT Docker Container
After=docker.service
Requires=docker.service

[Service]
TimeoutStartSec=0
Restart=always
ExecStartPre=-/usr/bin/docker stop long-novel-gpt
ExecStartPre=-/usr/bin/docker rm long-novel-gpt
ExecStart=/usr/bin/docker run --name long-novel-gpt -p 80:80 --env-file /path/to/.env -d maoxiaoyuz/long-novel-gpt:latest

[Install]
WantedBy=multi-user.target
```

Save this file as `/etc/systemd/system/long-novel-gpt.service`, then enable and start the service:

```bash
sudo systemctl enable long-novel-gpt
sudo systemctl start long-novel-gpt
```

Sources: [readme.md:70-86]()

---

# Page: Backend API

# Backend API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app.py
- backend/backend_utils.py
- docker_build.sh

</details>



This document details the Flask-based backend API of the Long-Novel-GPT system, which serves as the bridge between the user interfaces and the core novel generation functionality. The API provides endpoints for novel generation, text processing, prompt management, and system health monitoring.

For information about LLM integration, see [LLM Integration](#3), and for details about the novel generation pipeline, see [Novel Generation Pipeline](#2.2).

## Overview

The Backend API serves as the central communication hub for the Long-Novel-GPT system, handling requests from the frontend interfaces and orchestrating the novel generation processes. It is implemented as a Flask application with CORS support to allow cross-origin requests.

```mermaid
graph TD
    subgraph "Client Applications"
        WebUI["Web Interface"]
        GradioUI["Gradio Interface"]
    end

    subgraph "Backend API"
        FlaskApp["Flask Application"]
        
        HealthEndpoint["/health"]
        PromptsEndpoint["/prompts"]
        WriteEndpoint["/write"]
        SummaryEndpoint["/summary"]
        StopStreamEndpoint["/stop_stream"]
        SettingsEndpoint["Settings Blueprint"]
        
        StreamManagement["Stream Management"]
        NovelWriterFactory["Novel Writer Factory"]
    end
    
    subgraph "Core Components"
        Writers["Novel Writers"]
        LLMManager["LLM API Layer"]
        PromptSystem["Prompt Processing"]
    end
    
    WebUI -->|"HTTP/SSE Requests"| FlaskApp
    GradioUI -->|"HTTP/SSE Requests"| FlaskApp
    
    FlaskApp --> HealthEndpoint & PromptsEndpoint & WriteEndpoint & SummaryEndpoint & StopStreamEndpoint & SettingsEndpoint
    
    WriteEndpoint --> StreamManagement
    SummaryEndpoint --> StreamManagement
    StopStreamEndpoint --> StreamManagement
    
    WriteEndpoint --> NovelWriterFactory
    NovelWriterFactory --> Writers
    
    Writers --> LLMManager
    Writers --> PromptSystem
```

Sources: [backend/app.py:4-7](), [backend/app.py:20-27](), [backend/app.py:34-39](), [backend/app.py:94-96](), [backend/app.py:226-275](), [backend/app.py:278-327](), [backend/app.py:332-338]()

## API Configuration

The Backend API can be configured through environment variables:

| Environment Variable | Description | Default Value |
|---------------------|-------------|---------------|
| BACKEND_HOST | Host address to bind the API server | 0.0.0.0 |
| BACKEND_PORT | Port number for the API server | 7869 |

Additionally, the application can be configured to limit resource usage in online demo mode:

| Configuration | Description |
|---------------|-------------|
| MAX_THREAD_NUM | Maximum number of threads for parallel processing |
| MAX_NOVEL_SUMMARY_LENGTH | Maximum length for novel summaries |
| ENABLE_ONLINE_DEMO | Flag to enable online demo mode with restrictions |

Sources: [backend/app.py:24-31](), [backend/app.py:132-134]()

## API Endpoints

### Health Check

```
GET /health
```

Returns the current health status of the API server.

**Response:**
```json
{
    "status": "healthy",
    "timestamp": 1234567890
}
```

Sources: [backend/app.py:34-39]()

### Prompts

```
GET /prompts
```

Returns available prompts for different writing modes (outline, plot, draft).

**Response:**
```json
{
    "outline": {
        "prompt_names": ["新建章节", "扩写章节", "润色章节"],
        "新建章节": {"content": "..."},
        ...
    },
    "plot": {...},
    "draft": {...}
}
```

Sources: [backend/app.py:71-96]()

### Write

```
POST /write
```

Initiates a novel writing process with the specified parameters.

**Request Body:**
```json
{
    "writer_mode": "draft",  // Can be "draft", "outline", or "plot"
    "chunk_list": [[]],      // 2D array of text chunks
    "chunk_span": [0, 1],    // Range of chunks to process
    "prompt_content": "...",  // Prompt text
    "x_chunk_length": 1000,  // Max length for input chunks
    "y_chunk_length": 1000,  // Max length for output chunks
    "main_model": "openai/gpt-3.5-turbo",  // Main LLM provider/model
    "sub_model": "openai/gpt-3.5-turbo",   // Secondary LLM provider/model
    "global_context": {},    // Context information
    "only_prompt": false,    // If true, returns only prompt information
    "settings": {
        "MAX_THREAD_NUM": 3  // Max threads for parallel processing
    }
}
```

**Response:**
Server-Sent Events (SSE) stream with JSON data:
```json
{
    "stream_id": "1234567890"  // First event contains the stream ID
}
```

```json
{
    "done": false,           // Whether processing is complete
    "chunk_type": "init",    // "init" for full chunks, "delta" for incremental updates
    "chunk_list": [...],     // Updated chunk data
    "msg": "Processing..."   // Status message
}
```

Sources: [backend/app.py:131-224](), [backend/app.py:226-275]()

### Summary

```
POST /summary
```

Processes a novel text to generate a summary, extract characters, and analyze relationships.

**Request Body:**
```json
{
    "content": "...",       // Novel text content
    "novel_name": "...",    // Name of the novel
    "main_model": "openai/gpt-3.5-turbo",  // Main LLM provider/model
    "sub_model": "openai/gpt-3.5-turbo",   // Secondary LLM provider/model
    "settings": {
        "MAX_NOVEL_SUMMARY_LENGTH": 10000,  // Max length for the summary
        "MAX_THREAD_NUM": 3                // Max threads for parallel processing
    }
}
```

**Response:**
Server-Sent Events (SSE) stream with JSON data containing progress updates and the final summary.

Sources: [backend/app.py:278-327]()

### Stop Stream

```
POST /stop_stream
```

Stops an active stream by its ID.

**Request Body:**
```json
{
    "stream_id": "1234567890"  // ID of the stream to stop
}
```

**Response:**
```json
{
    "success": true
}
```

Sources: [backend/app.py:329-338]()

## Request Processing Flow

The following diagram illustrates how the `/write` endpoint processes requests:

```mermaid
sequenceDiagram
    participant Client
    participant WriteEndpoint as "/write Endpoint"
    participant WriterFactory as "load_novel_writer"
    participant Writer as "Novel Writer"
    participant LLM as "LLM API"
    
    Client->>WriteEndpoint: POST /write (JSON payload)
    Note over WriteEndpoint: Generate stream_id
    WriteEndpoint->>Client: SSE: {"stream_id": "1234567890"}
    
    WriteEndpoint->>WriterFactory: Call with writer_mode and parameters
    WriterFactory->>Writer: Create appropriate writer instance
    
    alt writer_mode is "draft"
        Writer->>Writer: Map text without LLM
    end
    
    WriteEndpoint->>Writer: Call write() with prompt_content
    
    loop For each chunk in generator
        Writer->>LLM: Process chunk with LLM
        LLM->>Writer: Return processed text
        Writer->>WriteEndpoint: Yield processed chunk
        WriteEndpoint->>Client: SSE: {"chunk_type": "delta/init", "chunk_list": [...]}
        
        Note over WriteEndpoint: Check if stream stopped
        alt stream stopped
            WriteEndpoint->>WriteEndpoint: Break processing loop
        end
    end
    
    Writer->>WriteEndpoint: Complete processing
    WriteEndpoint->>Client: SSE: {"done": true, "chunk_list": [...]}
```

Sources: [backend/app.py:131-224](), [backend/app.py:226-275]()

## Novel Writer Factory

The backend API uses a factory function to create the appropriate novel writer based on the requested mode:

```mermaid
graph TD
    subgraph "load_novel_writer Function"
        Input["Inputs:
               writer_mode,
               chunk_list,
               global_context,
               x_chunk_length,
               y_chunk_length,
               main_model,
               sub_model,
               max_thread_num"]
        
        WriterMode{"writer_mode?"}
        ConfigCreate["Create base configuration"]
        
        DraftConfig["Set global_context = {}"]
        OutlineConfig["Set global_context = {'summary': global_context}"]
        PlotConfig["Set global_context = {'chapter': global_context}"]
        
        DraftWriter["Create DraftWriter"]
        OutlineWriter["Create OutlineWriter"]
        PlotWriter["Create PlotWriter"]
        
        ErrorCase["Raise ValueError"]
        
        Output["Return Novel Writer instance"]
    end
    
    Input --> ConfigCreate
    ConfigCreate --> WriterMode
    
    WriterMode -->|"draft"| DraftConfig
    WriterMode -->|"outline"| OutlineConfig
    WriterMode -->|"plot"| PlotConfig
    WriterMode -->|"unknown"| ErrorCase
    
    DraftConfig --> DraftWriter
    OutlineConfig --> OutlineWriter
    PlotConfig --> PlotWriter
    
    DraftWriter & OutlineWriter & PlotWriter --> Output
```

Sources: [backend/app.py:42-65]()

## Stream Management

The backend API uses Server-Sent Events (SSE) to provide real-time updates to clients:

```mermaid
graph TD
    subgraph "Stream Management System"
        StreamInit["Generate unique stream_id"]
        ActiveStreams["active_streams dictionary"]
        
        StreamGen["Stream generator function"]
        YieldData["Yield JSON data as SSE"]
        CheckActive["Check if stream is still active"]
        
        StopStream["stop_stream endpoint"]
        SetInactive["Set stream as inactive"]
        
        CleanUp["Remove stream from active_streams"]
    end
    
    StreamInit -->|"Add to"| ActiveStreams
    StreamGen -->|"Start streaming"| YieldData
    YieldData --> CheckActive
    
    CheckActive -->|"If active"| YieldData
    CheckActive -->|"If inactive"| CleanUp
    
    StopStream -->|"Find by ID"| ActiveStreams
    StopStream --> SetInactive
    
    SetInactive -->|"Updates"| ActiveStreams
    
    subgraph "Error Handling"
        TryCatch["try/catch/finally block"]
        ErrorResponse["Send error message"]
    end
    
    TryCatch -->|"On error"| ErrorResponse
    TryCatch -->|"Finally"| CleanUp
```

Sources: [backend/app.py:248-273](), [backend/app.py:288-325](), [backend/app.py:329-338]()

## Model Configuration

The backend API uses a utility function to convert provider/model strings into model configurations:

```mermaid
graph TD
    subgraph "get_model_config_from_provider_model Function"
        Input["Input: provider_model string
              (e.g., 'openai/gpt-3.5-turbo')"]
        
        Split["Split into provider and model"]
        GetConfig["Get provider config from API_SETTINGS"]
        
        ProviderCheck{"Provider type?"}
        
        DoubaoConfig["Find endpoint_id from available_models"]
        NormalConfig["Use provider config as is"]
        
        CleanConfig["Remove list fields from config"]
        
        Output["Return ModelConfig object"]
    end
    
    Input --> Split
    Split --> GetConfig
    GetConfig --> ProviderCheck
    
    ProviderCheck -->|"doubao"| DoubaoConfig
    ProviderCheck -->|"other"| NormalConfig
    
    DoubaoConfig & NormalConfig --> CleanConfig
    CleanConfig --> Output
```

Sources: [backend/backend_utils.py:3-22]()

## Integration with Novel Generation Pipeline

The backend API serves as the orchestration layer for the novel generation pipeline:

```mermaid
graph TD
    subgraph "Backend API Layer"
        WriteEndpoint["/write Endpoint"]
        SummaryEndpoint["/summary Endpoint"]
        PromptsEndpoint["/prompts Endpoint"]
    end
    
    subgraph "Novel Generation Pipeline"
        OutlineWriter["OutlineWriter"]
        PlotWriter["PlotWriter"]
        DraftWriter["DraftWriter"]
    end
    
    subgraph "Prompt System"
        PromptLoading["Prompt Loading"]
        PromptFormatting["Prompt Formatting"]
    end
    
    subgraph "LLM Integration"
        ModelConfig["ModelConfig"]
        LLMCalls["LLM API Calls"]
    end
    
    WriteEndpoint -->|"Creates"| OutlineWriter & PlotWriter & DraftWriter
    SummaryEndpoint -->|"Processes with"| LLMCalls
    PromptsEndpoint -->|"Serves"| PromptLoading
    
    OutlineWriter & PlotWriter & DraftWriter -->|"Use"| PromptFormatting
    OutlineWriter & PlotWriter & DraftWriter -->|"Call"| LLMCalls
    
    WriteEndpoint -->|"Configures"| ModelConfig
    ModelConfig -->|"Used by"| LLMCalls
```

Sources: [backend/app.py:14-19](), [backend/app.py:42-65](), [backend/app.py:131-161]()

## Deployment

The Backend API is designed to be deployed as part of a Docker container. The deployment can be done using the provided Docker build script:

```bash
# Build for multiple platforms
export DOCKER_BUILDKIT=1
docker buildx build --platform linux/amd64,linux/arm64 -t maoxiaoyuz/long-novel-gpt:latest . --push
```

When deployed, the API server will be accessible at the configured host and port (default: 0.0.0.0:7869).

Sources: [docker_build.sh:1-13](), [backend/app.py:340-341]()

## Error Handling

The API includes comprehensive error handling to ensure clients receive appropriate error messages:

```mermaid
graph TD
    subgraph "Error Handling Flow"
        TryCatch["try/catch block"]
        CatchError["Catch Exception"]
        FormatError["Format error response"]
        SendError["Send error to client"]
        
        subgraph "Write Endpoint Error Handling"
            WriteError["Error in write operation"]
            ChunkError["Apply error message to chunks"]
            WriteErrorResponse["Return error chunks"]
        end
        
        subgraph "Summary Endpoint Error Handling"
            SummaryError["Error in summary operation"]
            ProgressError["Set error in progress message"]
            SummaryErrorResponse["Return error message"]
        end
    end
    
    TryCatch -->|"On error"| CatchError
    CatchError -->|"Format"| FormatError
    FormatError -->|"Send"| SendError
    
    WriteError --> ChunkError
    ChunkError --> WriteErrorResponse
    
    SummaryError --> ProgressError
    ProgressError --> SummaryErrorResponse
```

Sources: [backend/app.py:260-269](), [backend/app.py:317-321]()