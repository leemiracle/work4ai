# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- main.py
- main.spec

</details>



This page provides a comprehensive introduction to the AI Novel Generator project, a system designed to automate the creation of coherent, long-form fictional narratives using large language models (LLMs). This document covers the project's purpose, key capabilities, high-level architecture, and main components.

For detailed information about specific system components, please refer to the dedicated pages in this wiki, such as [System Architecture](#2), [Prompt System](#3), or [Novel Generation Process](#4).

## Project Purpose and Goals

The AI Novel Generator is designed to solve the challenges associated with long-form narrative generation, particularly around maintaining consistency, character development, and logical plot progression across lengthy texts. The system aims to:

1. Facilitate the creation of complete novels with cohesive narratives
2. Maintain consistency of character development, setting, and plot
3. Support various genres and story structures 
4. Provide an intuitive interface for guiding and customizing the generation process

Sources: [README.md:3-22]()

## Core Capabilities

The AI Novel Generator implements a multi-stage approach to novel creation, with specialized components for different aspects of the generation process:

| Module | Key Capabilities |
|--------|-----------------|
| 🎨 Novel Setting Workshop | World-building architecture, character design, plot blueprinting |
| 📖 Intelligent Chapter Generation | Multi-stage generation ensuring narrative coherence |
| 🧠 State Tracking System | Character development trajectories, foreshadowing management |
| 🔍 Semantic Retrieval Engine | Vector-based long-range context consistency maintenance |
| 📚 Knowledge Base Integration | Support for local document references |
| ✅ Automatic Review Mechanism | Detection of plot contradictions and logical conflicts |
| 🖥 Visual Workbench | End-to-end GUI operations, unified configuration/generation/review |

Sources: [README.md:9-17]()

## System Architecture Overview

The system follows a modular, layered architecture pattern that separates user interface, application logic, model integration, and data storage concerns:

```mermaid
graph TD
    User["User"] --- GUI
    
    subgraph "User Interface Layer"
        GUI["GUI/Main Window"] --- ConfigTab["Configuration Tab"]
        GUI --- ChaptersTab["Chapters Management"]
        GUI --- GenerationControls["Novel Generation Controls"]
    end
    
    subgraph "Application Logic Layer"
        NovelGenerator["NovelGenerator"] --- Architecture["Architecture Generator"]
        NovelGenerator --- Blueprint["Chapter Blueprint Generator"]
        NovelGenerator --- ChapterGen["Chapter Generator"]
        NovelGenerator --- Finalization["Chapter Finalization"]
        NovelGenerator --- Consistency["ConsistencyChecker"]
    end
    
    subgraph "Model Integration Layer"
        LLMAdapters["LLM Adapters"] --- OpenAIAdapter["OpenAIAdapter"]
        LLMAdapters --- OllamaAdapter["OllamaAdapter"]
        LLMAdapters --- GeminiAdapter["GeminiAdapter"]
        LLMAdapters --- OtherLLMAdapters["Other LLM Adapters"]
        
        EmbeddingAdapters["Embedding Adapters"] --- OpenAIEmbedding["OpenAIEmbeddingAdapter"]
        EmbeddingAdapters --- OllamaEmbedding["OllamaEmbeddingAdapter"]
        EmbeddingAdapters --- OtherEmbeddings["Other Embedding Adapters"]
    end
    
    subgraph "Data Layer"
        Prompts["Prompt Definitions"]
        VectorStore["Vector Database"]
        FileStorage["File Storage"]
    end
    
    GUI --- NovelGenerator
    NovelGenerator --- LLMAdapters
    NovelGenerator --- EmbeddingAdapters
    NovelGenerator --- Prompts
    NovelGenerator --- VectorStore
    NovelGenerator --- FileStorage
    ConfigTab --- LLMAdapters
    ConfigTab --- EmbeddingAdapters
```

Sources: [README.md:86-99](), [main.py:1-12]()

## Core Files and Components

The project is organized into several key files, each responsible for specific functionalities:

| File | Description |
|------|-------------|
| `main.py` | Entry point that initializes and launches the GUI application |
| `ui.py` | Defines the graphical user interface using CustomTkinter |
| `novel_generator.py` | Implements the core novel generation logic |
| `consistency_checker.py` | Handles consistency checking to prevent plot contradictions |
| `chapter_directory_parser.py` | Parses chapter directories and outlines |
| `embedding_adapters.py` | Provides adapter interfaces for embedding models |
| `llm_adapters.py` | Implements adapter patterns for various LLM providers |
| `prompt_definitions.py` | Contains prompt templates for different generation stages |
| `utils.py` | Utility functions for file operations and common tasks |
| `config_manager.py` | Manages configuration (API keys, model parameters, etc.) |

Sources: [README.md:86-99]()

## Novel Generation Process Flow

The novel generation process follows a structured workflow consisting of several distinct stages:

```mermaid
flowchart TD
    Start(["Start"]) --> Configure["Configure System Settings"]
    Configure --> GenerateArch["Generate Novel Architecture"]
    GenerateArch --> GenerateBlueprint["Generate Chapter Blueprint"]
    GenerateBlueprint --> ChapterLoop{"Generate Chapters"}
    
    ChapterLoop --> GenerateChapter["Generate Chapter Draft"]
    GenerateChapter --> EditChapter["Edit Chapter"]
    EditChapter --> CheckConsistency["Check Consistency"]
    CheckConsistency --> |"Issues Found"| EditChapter
    CheckConsistency --> |"No Issues"| FinalizeChapter["Finalize Chapter"]
    FinalizeChapter --> |"More Chapters"| ChapterLoop
    FinalizeChapter --> |"All Chapters Done"| Complete(["Complete Novel"])
    
    subgraph "Architecture Generation"
        GenerateArch --> CoreSeed["Generate Core Seed"]
        CoreSeed --> CharDynamics["Generate Character Dynamics"]
        CharDynamics --> WorldBuilding["Generate World Building"]
        WorldBuilding --> PlotArch["Generate Plot Architecture"]
    end
    
    subgraph "Chapter Generation"
        GenerateChapter --> LoadContext["Load Relevant Context"]
        LoadContext --> RetrieveKnowledge["Retrieve Knowledge"]
        RetrieveKnowledge --> FilterKnowledge["Filter Knowledge"]
        FilterKnowledge --> CreatePrompt["Create Chapter Prompt"]
        CreatePrompt --> InvokeLLM["Invoke LLM"]
    end
    
    subgraph "Finalization"
        FinalizeChapter --> UpdateGlobalSummary["Update Global Summary"]
        UpdateGlobalSummary --> UpdateCharacterState["Update Character State"]
        UpdateCharacterState --> StoreVectors["Update Vector Store"]
    end
```

Sources: [README.md:169-209]()

## Model Integration Architecture

The system uses an adapter pattern to support multiple LLM and embedding model providers, allowing for flexible integration with different AI services:

```mermaid
classDiagram
    class BaseLLMAdapter {
        <<abstract>>
        +invoke(prompt: str): str
    }
    
    class BaseEmbeddingAdapter {
        <<abstract>>
        +embed_documents(texts: List[str]): List[List[float]]
        +embed_query(query: str): List[float]
    }
    
    class LLMFactory {
        +create_llm_adapter(interface_format, params): BaseLLMAdapter
    }
    
    class EmbeddingFactory {
        +create_embedding_adapter(interface_format, params): BaseEmbeddingAdapter
    }
    
    BaseLLMAdapter <|-- OpenAIAdapter
    BaseLLMAdapter <|-- GeminiAdapter
    BaseLLMAdapter <|-- OllamaAdapter
    BaseLLMAdapter <|-- AzureOpenAIAdapter
    
    BaseEmbeddingAdapter <|-- OpenAIEmbeddingAdapter
    BaseEmbeddingAdapter <|-- OllamaEmbeddingAdapter
    BaseEmbeddingAdapter <|-- AzureOpenAIEmbeddingAdapter
    
    LLMFactory --> BaseLLMAdapter: "creates"
    EmbeddingFactory --> BaseEmbeddingAdapter: "creates"
    
    class NovelGenerator {
        -llm_adapter: BaseLLMAdapter
        -embedding_adapter: BaseEmbeddingAdapter
        +generate_chapter()
        +check_consistency()
    }
    
    NovelGenerator --> BaseLLMAdapter: "uses"
    NovelGenerator --> BaseEmbeddingAdapter: "uses"
```

Sources: [README.md:129-140](), [main.spec:6-21]()

## Technical Requirements and Dependencies

The system requires the following technical components:

- **Python 3.9+** runtime environment (recommended 3.10-3.12)
- **pip** package manager
- Valid API keys or local model interface for:
  - Cloud services: OpenAI / DeepSeek / etc.
  - Local services: Ollama or other OpenAI-compatible interfaces

Key libraries and dependencies include:

```
- customtkinter (UI framework)
- langchain and langgraph (prompt orchestration)
- openai, google-genai (model providers)
- nltk, sentence_transformers (text processing)
- chromadb (vector database)
- pydantic (data validation)
```

Sources: [README.md:44-51](), [main.spec:6-21]()

## Configuration System

The system is highly configurable through a JSON configuration file (`config.json`), allowing users to customize both LLM settings and novel generation parameters:

| Configuration Category | Key Parameters |
|------------------------|----------------|
| Model Configuration | API keys, base URLs, model names, temperature settings |
| Embedding Configuration | Embedding model, service URL, retrieval parameters |
| Novel Parameters | Topic, genre, chapter count, word count per chapter |
| File Storage | Output file paths |

Sources: [README.md:105-125]()

## Project Roadmap and Status

The AI Novel Generator project is under active development, with recent additions including:

- Character library functionality
- Word count display
- Improved guidance controls for character dynamics, world building, and plot architecture
- Terminal logs for prompt analysis and debugging

For detailed information on specific components and processes, please refer to the dedicated pages in this wiki.

Sources: [README.md:23-31]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md
- main.py

</details>



This document provides a detailed overview of the AI Novel Generator's system architecture, explaining the key components, their interactions, and the data flow throughout the system. It covers the high-level architectural design principles and the technical structure of the application.

For specific details about the UI implementation, see [User Interface](#2.1). For information on model integration, see [Model Integration](#2.2). For details about core generation components, see [Core Components](#2.3).

## High-Level Architecture Overview

The AI Novel Generator follows a layered architecture pattern that separates concerns and promotes modularity. The system is organized into four primary layers:

```mermaid
graph TD
    User["User"] --- GUI
    
    subgraph "User Interface Layer"
        GUI["GUI/Main Window"] --- ConfigTab["Configuration Tab"]
        GUI --- ChaptersTab["Chapters Management"]
        GUI --- GenerationControls["Novel Generation Controls"]
    end
    
    subgraph "Application Logic Layer"
        NovelGenerator["Novel Generator Core"] --- Architecture["Architecture Generator"]
        NovelGenerator --- Blueprint["Chapter Blueprint Generator"]
        NovelGenerator --- ChapterGen["Chapter Generator"]
        NovelGenerator --- Finalization["Chapter Finalization"]
        NovelGenerator --- Consistency["Consistency Checker"]
    end
    
    subgraph "Model Integration Layer"
        LLMAdapters["LLM Adapters"] --- OpenAIAdapter["OpenAI Adapter"]
        LLMAdapters --- OllamaAdapter["Ollama Adapter"]
        LLMAdapters --- GeminiAdapter["Gemini Adapter"]
        LLMAdapters --- OtherLLMAdapters["Other LLM Adapters"]
        
        EmbeddingAdapters["Embedding Adapters"] --- OpenAIEmbedding["OpenAI Embedding"]
        EmbeddingAdapters --- OllamaEmbedding["Ollama Embedding"]
        EmbeddingAdapters --- OtherEmbeddings["Other Embedding Adapters"]
    end
    
    subgraph "Data Layer"
        Prompts["Prompt Definitions"]
        VectorStore["Vector Database"]
        FileStorage["File Storage"]
    end
    
    GUI --- NovelGenerator
    NovelGenerator --- LLMAdapters
    NovelGenerator --- EmbeddingAdapters
    NovelGenerator --- Prompts
    NovelGenerator --- VectorStore
    NovelGenerator --- FileStorage
    ConfigTab --- LLMAdapters
    ConfigTab --- EmbeddingAdapters
```

**Layer Responsibilities:**

1. **User Interface Layer:** Handles user interactions through a GUI built with customtkinter, allowing configuration and control of the novel generation process.

2. **Application Logic Layer:** Contains the core business logic for generating novel architectures, chapter blueprints, and chapter content, implementing consistency checks and finalizing chapters.

3. **Model Integration Layer:** Provides a unified interface to various LLM and embedding models through adapter patterns, isolating the core system from specific API implementations.

4. **Data Layer:** Manages storage and retrieval of prompts, vector embeddings, and generated novel content.

Sources: [README.md:86-101](), [main.py:1-12]()

## Component Relationships and Interactions

The following diagram illustrates the primary components of the system and their relationships:

```mermaid
classDiagram
    class NovelGeneratorGUI {
        -novel_generator: NovelGenerator
        -config_manager: ConfigManager
        +initialize_ui()
        +handle_generate_setting()
        +handle_generate_directory()
        +handle_generate_chapter()
        +handle_finalize_chapter()
        +handle_consistency_check()
    }
    
    class NovelGenerator {
        -llm_adapter: BaseLLMAdapter
        -embedding_adapter: BaseEmbeddingAdapter
        -config: dict
        +generate_novel_architecture()
        +generate_chapter_blueprint()
        +generate_chapter()
        +finalize_chapter()
        +check_consistency()
    }
    
    class ConsistencyChecker {
        -llm_adapter: BaseLLMAdapter
        +check_consistency()
    }
    
    class BaseLLMAdapter {
        <<interface>>
        +invoke(prompt: str): str
    }
    
    class BaseEmbeddingAdapter {
        <<interface>>
        +embed_documents(texts: List[str]): List[List[float]]
        +embed_query(query: str): List[float]
    }
    
    class ConfigManager {
        +load_config()
        +save_config()
        +get_config()
    }
    
    class PromptDefinitions {
        +CORE_SEED_PROMPT: str
        +CHARACTER_DYNAMICS_PROMPT: str
        +WORLD_BUILDING_PROMPT: str
        +PLOT_ARCHITECTURE_PROMPT: str
        +CHAPTER_BLUEPRINT_PROMPT: str
        +CHAPTER_DRAFT_PROMPT: str
    }
    
    NovelGeneratorGUI --> NovelGenerator: uses
    NovelGeneratorGUI --> ConfigManager: uses
    NovelGenerator --> BaseLLMAdapter: uses
    NovelGenerator --> BaseEmbeddingAdapter: uses
    NovelGenerator --> ConsistencyChecker: uses
    NovelGenerator --> PromptDefinitions: uses
    ConsistencyChecker --> BaseLLMAdapter: uses
```

**Key Component Interactions:**

1. **NovelGeneratorGUI:** The entry point for user interactions, initiating various generation tasks through the NovelGenerator component.

2. **NovelGenerator:** The central component that orchestrates the novel generation process, utilizing LLM and embedding adapters for AI-powered generation.

3. **Adapter Components:** Both LLM and embedding adapters provide unified interfaces to various AI services, allowing the system to work with different models without changing the core logic.

4. **ConsistencyChecker:** A specialized component that validates narrative consistency across chapters.

5. **ConfigManager:** Handles loading, saving, and providing access to system configuration.

6. **PromptDefinitions:** Contains templates for all prompts used in the generation process.

Sources: [README.md:86-101]()

## Data Flow Architecture

The following diagram illustrates the data flow during the chapter generation process, which is the central functionality of the system:

```mermaid
graph TD
    subgraph "Input Data"
        UserGuidance["User Guidance"]
        NovelArchitecture["Novel Architecture"]
        ChapterBlueprint["Chapter Blueprint"]
        PreviousChapters["Previous Chapters"]
        CharacterState["Character State"]
        GlobalSummary["Global Summary"]
    end
    
    subgraph "Processing Components"
        BuildPrompt["Build Chapter Prompt"]
        VectorRetrieval["Vector Retrieval"]
        LLMAdapter["LLM Adapter"]
        EmbeddingAdapter["Embedding Adapter"]
    end
    
    subgraph "Output Data"
        ChapterContent["Chapter Content"]
        UpdatedSummary["Updated Global Summary"]
        UpdatedCharacterState["Updated Character State"]
        VectorStore["Vector Store"]
    end
    
    UserGuidance --> BuildPrompt
    NovelArchitecture --> BuildPrompt
    ChapterBlueprint --> BuildPrompt
    PreviousChapters --> BuildPrompt
    CharacterState --> BuildPrompt
    GlobalSummary --> BuildPrompt
    
    PreviousChapters --> EmbeddingAdapter
    EmbeddingAdapter --> VectorStore
    BuildPrompt --> VectorRetrieval
    VectorStore --> VectorRetrieval
    
    VectorRetrieval --> BuildPrompt
    BuildPrompt --> LLMAdapter
    LLMAdapter --> ChapterContent
    
    ChapterContent --> UpdatedSummary
    ChapterContent --> UpdatedCharacterState
    ChapterContent --> EmbeddingAdapter
    EmbeddingAdapter --> VectorStore
```

**Data Flow Process:**

1. **Input Collection:** The system gathers inputs from multiple sources, including user guidance, novel architecture, chapter blueprint, previous chapters, character state, and global summary.

2. **Context Preparation:** These inputs are processed to build a comprehensive prompt for the LLM.

3. **Knowledge Retrieval:** Using vector embeddings, the system retrieves relevant context from previous chapters to maintain narrative consistency.

4. **Content Generation:** The LLM adapter processes the prompt to generate chapter content.

5. **State Updates:** The generated content is used to update the global summary, character states, and vector store for future reference.

This bidirectional flow ensures that each new chapter maintains consistency with the overall narrative while incorporating the specific requirements of the current chapter.

Sources: [README.md:169-205]()

## Adapter Pattern Implementation

The system employs the adapter pattern to provide a consistent interface for interacting with different LLM and embedding services:

```mermaid
classDiagram
    class BaseLLMAdapter {
        <<abstract>>
        +invoke(prompt: str): str
    }
    
    class BaseEmbeddingAdapter {
        <<abstract>>
        +embed_documents(texts: List[str]): List[List[float]]
        +embed_query(query: str): List[float]
    }
    
    class LLMFactory {
        +create_llm_adapter(interface_format, params): BaseLLMAdapter
    }
    
    class EmbeddingFactory {
        +create_embedding_adapter(interface_format, params): BaseEmbeddingAdapter
    }
    
    BaseLLMAdapter <|-- OpenAIAdapter
    BaseLLMAdapter <|-- GeminiAdapter
    BaseLLMAdapter <|-- OllamaAdapter
    BaseLLMAdapter <|-- AzureOpenAIAdapter
    
    BaseEmbeddingAdapter <|-- OpenAIEmbeddingAdapter
    BaseEmbeddingAdapter <|-- OllamaEmbeddingAdapter
    BaseEmbeddingAdapter <|-- AzureOpenAIEmbeddingAdapter
    
    LLMFactory --> BaseLLMAdapter: creates
    EmbeddingFactory --> BaseEmbeddingAdapter: creates
    
    class NovelGenerator {
        -llm_adapter: BaseLLMAdapter
        -embedding_adapter: BaseEmbeddingAdapter
        +generate_chapter()
        +check_consistency()
    }
    
    NovelGenerator --> BaseLLMAdapter: uses
    NovelGenerator --> BaseEmbeddingAdapter: uses
```

**Adapter Pattern Benefits:**

1. **Interface Standardization:** All LLM and embedding services are accessed through standardized interfaces, regardless of their native APIs.

2. **Service Interchangeability:** The system can easily switch between different AI services without changing the core generation logic.

3. **Extensibility:** New AI services can be integrated by simply implementing new adapter classes.

4. **Isolation:** Changes in external API specifications are contained within the corresponding adapter, protecting the rest of the system.

The factories create appropriate adapters based on the interface format specified in the configuration, allowing runtime selection of AI services.

Sources: [README.md:105-126]()

## Configuration Framework

The system uses a JSON-based configuration system to manage settings for LLM integration, embedding services, and novel generation parameters:

```mermaid
graph TD
    subgraph "Configuration UI"
        LLMConfigUI["LLM Configuration"]
        EmbeddingConfigUI["Embedding Configuration"]
        NovelParamsUI["Novel Parameters"]
        FilePathUI["File Path Settings"]
    end
    
    subgraph "Configuration Data"
        ConfigJSON["config.json"]
    end
    
    subgraph "External Services"
        OpenAI["OpenAI API"]
        Gemini["Google Gemini API"]
        Ollama["Ollama Local API"]
        Azure["Azure OpenAI API"]
        OtherAPIs["Other LLM/Embedding APIs"]
    end
    
    LLMConfigUI --> ConfigJSON
    EmbeddingConfigUI --> ConfigJSON
    NovelParamsUI --> ConfigJSON
    FilePathUI --> ConfigJSON
    
    ConfigJSON --> LLMAdapters["LLM Adapters"]
    ConfigJSON --> EmbeddingAdapters["Embedding Adapters"]
    
    LLMAdapters --> OpenAI
    LLMAdapters --> Gemini
    LLMAdapters --> Ollama
    LLMAdapters --> Azure
    LLMAdapters --> OtherAPIs
    
    EmbeddingAdapters --> OpenAI
    EmbeddingAdapters --> Ollama
    EmbeddingAdapters --> Azure
    EmbeddingAdapters --> OtherAPIs
```

**Configuration Categories:**

| Category | Parameters | Description |
|----------|------------|-------------|
| LLM Configuration | `api_key`, `base_url`, `interface_format`, `model_name`, `temperature`, `max_tokens` | Settings for the primary language model used for generation |
| Embedding Configuration | `embedding_api_key`, `embedding_interface_format`, `embedding_url`, `embedding_model_name`, `embedding_retrieval_k` | Settings for the embedding model used for vector search |
| Novel Parameters | `topic`, `genre`, `num_chapters`, `word_number` | Parameters defining the novel's characteristics |
| File Path | `filepath` | Location for storing generated content |

The configuration is stored in a `config.json` file and managed through the ConfigManager component, which provides methods for loading, saving, and accessing configuration values.

Sources: [README.md:105-148]()

## File Structure Overview

The AI Novel Generator's codebase is organized into a set of core files, each with specific responsibilities:

```mermaid
graph TD
    Main["main.py: Entry Point"] --> UI["ui.py: GUI Implementation"]
    UI --> NovelGen["novel_generator.py: Core Logic"]
    
    NovelGen --> LLMAdapters["llm_adapters.py: LLM Interface"]
    NovelGen --> EmbeddingAdapters["embedding_adapters.py: Embedding Interface"]
    NovelGen --> Prompts["prompt_definitions.py: AI Prompts"]
    NovelGen --> Consistency["consistency_checker.py: Consistency Checks"]
    NovelGen --> DirParser["chapter_directory_parser.py: Directory Parsing"]
    
    NovelGen --> Utils["utils.py: Utility Functions"]
    NovelGen --> ConfigManager["config_manager.py: Configuration Management"]
    
    ConfigManager --> ConfigFile["config.json: User Settings"]
    NovelGen --> VectorStore["vectorstore/: Vector Database"]
```

**Key Files and Their Roles:**

| File | Primary Responsibility |
|------|------------------------|
| `main.py` | Application entry point that initializes the GUI |
| `ui.py` | Implements the graphical user interface for novel generation |
| `novel_generator.py` | Contains the core novel generation logic |
| `llm_adapters.py` | Implements adapters for various LLM services |
| `embedding_adapters.py` | Implements adapters for various embedding services |
| `prompt_definitions.py` | Defines prompts used for different generation stages |
| `consistency_checker.py` | Implements logic for checking narrative consistency |
| `chapter_directory_parser.py` | Handles parsing of chapter directory structures |
| `utils.py` | Provides utility functions for file operations and other common tasks |
| `config_manager.py` | Manages configuration loading, saving, and access |
| `config.json` | Stores user configuration settings |
| `vectorstore/` | Directory for storing vector embeddings |

Sources: [README.md:86-101]()

## System Processing Flow

The following diagram illustrates the high-level process flow for novel generation:

```mermaid
flowchart TD
    Start([Start]) --> Configure["Configure System"]
    Configure --> GenerateArch["Generate Novel Architecture"]
    GenerateArch --> GenerateBlueprint["Generate Chapter Blueprint"]
    GenerateBlueprint --> ChapterLoop{"Generate Chapters"}
    
    ChapterLoop --> GenerateChapter["Generate Chapter Draft"]
    GenerateChapter --> EditChapter["Edit Chapter"]
    EditChapter --> CheckConsistency["Check Consistency"]
    CheckConsistency --> |"Issues Found"| EditChapter
    CheckConsistency --> |"No Issues"| FinalizeChapter["Finalize Chapter"]
    FinalizeChapter --> |"More Chapters"| ChapterLoop
    FinalizeChapter --> |"All Chapters Done"| Complete([Complete Novel])
```

**Process Stages:**

1. **System Configuration:** User configures LLM settings, embedding model settings, and novel parameters.

2. **Novel Architecture Generation:** The system generates the core novel structure, including character dynamics, world-building, and plot architecture.

3. **Chapter Blueprint Generation:** Based on the novel architecture, the system creates blueprints for each chapter.

4. **Chapter Generation Loop:** For each chapter, the system:
   - Generates a draft using relevant context
   - Allows user editing
   - Performs consistency checking
   - Finalizes the chapter

5. **Novel Completion:** Once all chapters are generated and finalized, the novel is complete.

This process combines automated generation with user intervention at key points, ensuring both efficiency and quality control.

Sources: [README.md:169-212]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- main.py
- ui/chapters_tab.py
- ui/generation_handlers.py
- ui/main_window.py

</details>



This page details the user interface (UI) component of the AI Novel Generator system, focusing on the structure, components, event handling, and interaction flows. The UI layer serves as the primary means for users to configure, generate, and manage AI-generated novels. 

For information about how the UI interacts with model adapters, see [Model Integration](#2.2). For details about the core novel generation components, see [Core Components](#2.3).

## Overview of the UI Architecture

The UI of the AI Novel Generator is built using the CustomTkinter framework (an extension of the standard Tkinter library) that provides a modern look and feel. The UI is structured as a tabbed interface where each tab handles a specific aspect of the novel generation process.

```mermaid
graph TD
    subgraph "Main UI Components"
        AppMain["main.py\nCTk Application"] --> MainWindow["NovelGeneratorGUI"]

        MainWindow --> |"Contains"| TabView["CTkTabview"]
        
        TabView --> MainTab["Main Tab\n(Configuration & Generation)"]
        TabView --> ConfigTab["Configuration Tab\n(LLM & Embedding settings)"]
        TabView --> SettingTab["Novel Architecture Tab"]
        TabView --> DirectoryTab["Chapter Blueprint Tab"]
        TabView --> CharacterTab["Character State Tab"]
        TabView --> SummaryTab["Global Summary Tab"]
        TabView --> ChaptersTab["Chapters Management Tab"]
    end

    subgraph "Event Handling"
        MainTab --> GenerationHandlers["Generation Handlers"]
        ConfigTab --> ConfigHandlers["Configuration Handlers"]
        SettingTab --> ArchitectureHandlers["Architecture Handlers"]
        DirectoryTab --> BlueprintHandlers["Blueprint Handlers"]
        ChaptersTab --> ChapterHandlers["Chapter Management Handlers"]
        
        GenerationHandlers --> ApplicationLogic["Application Logic Layer"]
    end
```

Sources: [main.py:1-13](), [ui/main_window.py:37-41](), [ui/main_window.py:127-140]()

## Main Window Structure

The `NovelGeneratorGUI` class serves as the primary container for all UI components. It initializes the main window and manages:

1. Configuration loading/saving
2. Tab creation and layout
3. UI event handling
4. Integration with the application logic layer

### UI Initialization Flow

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant GUI as "NovelGeneratorGUI"
    participant Tabs as "Tab Building Functions"
    participant Config as "Configuration Manager"
    
    Main->>GUI: Initialize GUI
    GUI->>Config: Load configuration
    Config-->>GUI: Return config data
    GUI->>GUI: Initialize variables
    GUI->>Tabs: Build main tab
    GUI->>Tabs: Build config tab
    GUI->>Tabs: Build novel params area
    GUI->>Tabs: Build optional buttons area
    GUI->>Tabs: Build setting tab
    GUI->>Tabs: Build directory tab
    GUI->>Tabs: Build character tab
    GUI->>Tabs: Build summary tab
    GUI->>Tabs: Build chapters tab
```

Sources: [ui/main_window.py:37-140](), [main.py:6-9]()

## Tab Components

The UI is organized into several tabs, each serving a distinct purpose in the novel generation workflow:

### Main Tab
Contains configuration settings and primary controls for novel generation, including:
- File path selection
- Novel topic and genre selection
- Chapter number and word count settings
- User guidance input
- Generation control buttons

### Configuration Tab
Provides settings for language model integration:
- LLM API configuration (OpenAI, Gemini, Ollama, etc.)
- Embedding model configuration
- Model parameter settings (temperature, max tokens, etc.)

### Novel Architecture Tab
Displays and enables editing of the overall novel structure:
- Core seed concept
- Character dynamics
- World building
- Plot architecture

### Chapter Blueprint Tab
Shows and allows editing of chapter outlines:
- Chapter synopses
- Chapter themes and goals
- Timeline information

### Character State Tab
Manages character information throughout the novel:
- Character personalities
- Character relationships
- Character development

### Global Summary Tab
Maintains a running summary of the novel's progress:
- Plot developments
- Critical events
- Narrative threads

### Chapters Management Tab
Provides tools for navigating and editing generated chapters:
- Chapter selection dropdown
- Previous/Next chapter navigation
- Chapter content editing
- Word count display

Sources: [ui/main_window.py:132-140](), [ui/chapters_tab.py:9-53]()

## Core UI Components and Event Handlers

The UI contains various interactive components that trigger important workflows:

### Generation Buttons and Handlers

| Button | Handler Function | Purpose |
|--------|------------------|---------|
| Generate Novel Architecture | `generate_novel_architecture_ui` | Creates the initial novel structure |
| Generate Chapter Blueprint | `generate_chapter_blueprint_ui` | Creates chapter outlines |
| Generate Chapter Draft | `generate_chapter_draft_ui` | Generates individual chapter content |
| Finalize Chapter | `finalize_chapter_ui` | Completes a chapter and updates global state |
| Check Consistency | `do_consistency_check` | Reviews narrative for inconsistencies |
| Import Knowledge | `import_knowledge_handler` | Adds external knowledge to the vector store |
| Clear Vector Store | `clear_vectorstore_handler` | Resets the knowledge database |

Sources: [ui/generation_handlers.py:21-71](), [ui/generation_handlers.py:73-113](), [ui/generation_handlers.py:115-300](), [ui/generation_handlers.py:302-384](), [ui/generation_handlers.py:386-432](), [ui/generation_handlers.py:434-500](), [ui/generation_handlers.py:502-515]()

## User Interaction Workflows

### Novel Generation Workflow

```mermaid
flowchart TD
    Start([Start]) --> ConfigurePath["Configure File Path"]
    ConfigurePath --> ConfigureModels["Configure AI Models"]
    ConfigureModels --> SetNovelParams["Set Novel Parameters\n(Topic, Genre, Chapters, etc.)"]
    SetNovelParams --> GenerateArchitecture["Generate Novel Architecture\ngenerateBTN → generate_novel_architecture_ui()"]
    GenerateArchitecture --> EditArchitecture["Edit Architecture if needed"]
    EditArchitecture --> GenerateBlueprint["Generate Chapter Blueprint\ngenerateBTN → generate_chapter_blueprint_ui()"]
    GenerateBlueprint --> EditBlueprint["Edit Blueprint if needed"]
    
    subgraph "Per-Chapter Loop"
        SetChapterNum["Set Chapter Number"]
        SetChapterParams["Set Chapter Parameters\n(Characters, Key Items, etc.)"]
        GenChapter["Generate Chapter Draft\ngenerateBTN → generate_chapter_draft_ui()"]
        EditChapter["Edit Chapter Content"]
        CheckConsistency["Check Consistency\ncheckBTN → do_consistency_check()"]
        FixIssues["Fix Issues if needed"]
        FinalizeChapter["Finalize Chapter\nfinalizeBTN → finalize_chapter_ui()"]
    end
    
    GenerateBlueprint --> SetChapterNum
    SetChapterNum --> SetChapterParams
    SetChapterParams --> GenChapter
    GenChapter --> EditChapter
    EditChapter --> CheckConsistency
    CheckConsistency --> FixIssues
    FixIssues --> FinalizeChapter
    FinalizeChapter --> |"Next Chapter"| SetChapterNum
    FinalizeChapter --> |"All Chapters Done"| CompletedNovel([Completed Novel])
```

Sources: [ui/generation_handlers.py:21-384]()

### Chapter Draft Generation Process

The chapter draft generation process is particularly noteworthy as it includes an interactive prompt editing feature:

```mermaid
sequenceDiagram
    participant User as "User"
    participant UI as "UI (Main Tab)"
    participant Handler as "generation_handlers.py"
    participant Prompt as "Prompt Builder"
    participant Dialog as "Prompt Edit Dialog"
    participant Generator as "Chapter Generator"
    
    User->>UI: Click "Generate Chapter"
    UI->>Handler: Call generate_chapter_draft_ui()
    Handler->>Handler: Collect parameters
    Handler->>Prompt: Call build_chapter_prompt()
    Prompt-->>Handler: Return prompt text
    Handler->>Dialog: Show editable prompt dialog
    Dialog-->>User: Display prompt for editing
    User->>Dialog: Edit prompt and confirm
    Dialog-->>Handler: Return edited prompt
    Handler->>Generator: Call generate_chapter_draft()
    Generator-->>Handler: Return generated text
    Handler->>UI: Update chapter textbox
```

Sources: [ui/generation_handlers.py:115-300]()

## Chapter Management Interface

The chapters management tab provides a dedicated interface for working with generated chapters:

```mermaid
graph TD
    subgraph "Chapters Management Tab"
        NavControls["Navigation Controls"] --> PrevBtn["Previous Chapter Button"]
        NavControls --> NextBtn["Next Chapter Button"]
        NavControls --> ChapterSelect["Chapter Dropdown Menu"]
        NavControls --> SaveBtn["Save Changes Button"]
        NavControls --> RefreshBtn["Refresh List Button"]
        
        ChapterView["Chapter Content View\n(CTkTextbox)"]
        WordCount["Word Count Display"]
        
        ChapterSelect --> |"Select"| LoadChapter["load_chapter_content()"]
        LoadChapter --> ChapterView
        ChapterView --> |"Update"| WordCount
        
        SaveBtn --> |"Save"| SaveChapter["save_current_chapter()"]
        SaveChapter --> ChapterFile["Chapter File\n(chapters/chapter_X.txt)"]
        
        PrevBtn --> |"Navigate"| PrevChapter["prev_chapter()"]
        NextBtn --> |"Navigate"| NextChapter["next_chapter()"]
        
        RefreshBtn --> |"Refresh"| RefreshList["refresh_chapters_list()"]
    end
```

Sources: [ui/chapters_tab.py:9-53](), [ui/chapters_tab.py:57-83](), [ui/chapters_tab.py:84-98](), [ui/chapters_tab.py:99-113](), [ui/chapters_tab.py:114-140]()

## UI-Backend Integration

The UI integrates with the backend components through handler functions that serve as bridges between user actions and the application logic:

```mermaid
graph TD
    subgraph "UI Layer"
        Events["UI Events\n(Button Clicks, Selection Changes)"]
        Handlers["UI Event Handlers\n(generation_handlers.py)"]
    end
    
    subgraph "Application Logic Layer"
        NovelGenerator["Novel Generator Functions"]
        ChapterGenerator["Chapter Generation Functions"]
        Finalization["Finalization Functions"]
        ConsistencyChecker["Consistency Checker"]
    end
    
    subgraph "Model Integration Layer"
        LLMAdapter["LLM Adapters"]
        EmbeddingAdapter["Embedding Adapters"]
    end
    
    Events --> Handlers
    Handlers --> NovelGenerator
    Handlers --> ChapterGenerator
    Handlers --> Finalization
    Handlers --> ConsistencyChecker
    
    NovelGenerator --> LLMAdapter
    ChapterGenerator --> LLMAdapter
    ChapterGenerator --> EmbeddingAdapter
    Finalization --> LLMAdapter
    Finalization --> EmbeddingAdapter
    ConsistencyChecker --> LLMAdapter
```

Sources: [ui/generation_handlers.py:1-20](), [ui/main_window.py:341-367]()

## Error Handling and Thread Management

The UI implements robust error handling and uses threading to prevent blocking the UI during long-running operations:

### Error Handling Pattern

```mermaid
graph TD
    subgraph "UI Thread"
        Action["User Action"]
        Handler["Event Handler"]
        ButtonDisable["Disable Button"]
        ButtonEnable["Enable Button"]
        DisplayError["Display Error"]
    end
    
    subgraph "Worker Thread"
        Operation["Long-running Operation"]
        TryCatch["try-except Block"]
        Exception["Exception"]
    end
    
    Action --> Handler
    Handler --> ButtonDisable
    Handler --> |"Start Thread"| Operation
    Operation --> TryCatch
    TryCatch --> |"Success"| ButtonEnable
    TryCatch --> |"Error"| Exception
    Exception --> DisplayError
    DisplayError --> ButtonEnable
```

Sources: [ui/generation_handlers.py:21-71](), [ui/main_window.py:160-173]()

## Key UI Classes and Components

The UI is built around several key classes and components:

| Component | File | Purpose |
|-----------|------|---------|
| `NovelGeneratorGUI` | ui/main_window.py | Main UI container class |
| `CTkTabview` | (CustomTkinter) | Tab container for the interface |
| `CTkTextbox` | (CustomTkinter) | Text editing areas |
| `CTkButton` | (CustomTkinter) | Action buttons |
| `CTkFrame` | (CustomTkinter) | UI layout containers |
| `TextWidgetContextMenu` | ui/context_menu.py | Right-click menu for text areas |
| `RoleLibrary` | ui/role_library.py | Character management interface |

Sources: [ui/main_window.py:37-41](), [ui/main_window.py:127-140](), [ui/chapters_tab.py:42-52]()

This page provides an overview of the user interface components and interactions. The UI serves as the entry point for users to interact with the AI Novel Generator system, providing tools for configuring, generating, and managing novel content.

---

# Page: Model Integration

# Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- embedding_adapters.py
- llm_adapters.py
- requirements.txt
- tooltips.py
- ui/config_tab.py

</details>



This document details how the AI Novel Generator connects to various LLM (Large Language Model) and embedding model providers through a unified adapter pattern. It covers the system's model integration architecture, supported providers, and how the application maintains a consistent interface regardless of the underlying AI service being used.

For information about core generation components that use these models, see [Core Components](#2.3). For details on the novel generation process, see [Novel Generation Process](#4).

## Adapter Pattern Architecture

The AI Novel Generator employs the adapter pattern to create a consistent interface for interacting with different AI model providers. This architectural approach ensures that the core novel generation logic can work with any supported AI service without modification.

```mermaid
classDiagram
    class BaseLLMAdapter {
        <<abstract>>
        +invoke(prompt: str): str
    }
    
    class BaseEmbeddingAdapter {
        <<abstract>>
        +embed_documents(texts: List[str]): List[List[float]]
        +embed_query(query: str): List[float]
    }
    
    BaseLLMAdapter <|-- OpenAIAdapter
    BaseLLMAdapter <|-- GeminiAdapter
    BaseLLMAdapter <|-- OllamaAdapter
    BaseLLMAdapter <|-- AzureOpenAIAdapter
    BaseLLMAdapter <|-- AzureAIAdapter
    BaseLLMAdapter <|-- MLStudioAdapter
    BaseLLMAdapter <|-- DeepSeekAdapter
    BaseLLMAdapter <|-- VolcanoEngineAIAdapter
    BaseLLMAdapter <|-- SiliconFlowAdapter
    
    BaseEmbeddingAdapter <|-- OpenAIEmbeddingAdapter
    BaseEmbeddingAdapter <|-- AzureOpenAIEmbeddingAdapter
    BaseEmbeddingAdapter <|-- OllamaEmbeddingAdapter
    BaseEmbeddingAdapter <|-- MLStudioEmbeddingAdapter
    BaseEmbeddingAdapter <|-- GeminiEmbeddingAdapter
    BaseEmbeddingAdapter <|-- SiliconFlowEmbeddingAdapter
    
    class NovelGenerator {
        -llm_adapter: BaseLLMAdapter
        -embedding_adapter: BaseEmbeddingAdapter
        +generate_novel()
    }
    
    NovelGenerator --> BaseLLMAdapter: uses
    NovelGenerator --> BaseEmbeddingAdapter: uses
```

Sources: [llm_adapters.py:33-39](), [embedding_adapters.py:22-30]()

## LLM Adapters

LLM adapters provide a standardized way to send prompts to different language models and receive their responses.

### Base LLM Adapter Interface

All LLM adapters implement the `BaseLLMAdapter` abstract base class, which defines a single method:

- `invoke(prompt: str) -> str`: Sends a prompt to the LLM and returns the generated response

```mermaid
classDiagram
    class BaseLLMAdapter {
        <<abstract>>
        +invoke(prompt: str): str
    }
    
    class create_llm_adapter {
        <<factory function>>
        +create_llm_adapter(interface_format, base_url, model_name, api_key, temperature, max_tokens, timeout): BaseLLMAdapter
    }
    
    create_llm_adapter --> BaseLLMAdapter: creates
```

Sources: [llm_adapters.py:33-39](), [llm_adapters.py:341-376]()

### Supported LLM Providers

The system supports multiple LLM providers through specialized adapter implementations:

| Provider | Adapter Class | Description |
|----------|--------------|-------------|
| DeepSeek | `DeepSeekAdapter` | Adapter for DeepSeek models |
| OpenAI | `OpenAIAdapter` | Adapter for OpenAI's models (GPT-4, etc.) |
| Azure OpenAI | `AzureOpenAIAdapter` | Adapter for Azure-hosted OpenAI models |
| Azure AI | `AzureAIAdapter` | Adapter for Azure AI models using inference API |
| Ollama | `OllamaAdapter` | Adapter for locally deployed models via Ollama |
| ML Studio | `MLStudioAdapter` | Adapter for models deployed on ML Studio |
| Gemini | `GeminiAdapter` | Adapter for Google's Gemini models |
| Volcano Engine | `VolcanoEngineAIAdapter` | Adapter for Volcano Engine AI services |
| Silicon Flow | `SiliconFlowAdapter` | Adapter for Silicon Flow AI services |

Each adapter handles the specific API requirements, authentication, and response parsing for its respective provider while maintaining the same interface for the application logic.

Sources: [llm_adapters.py:40-340]()

### LLM Adapter Factory

The system uses a factory function `create_llm_adapter()` to instantiate the appropriate adapter based on the user's configuration:

```python
def create_llm_adapter(
    interface_format: str,
    base_url: str,
    model_name: str,
    api_key: str,
    temperature: float,
    max_tokens: int,
    timeout: int
) -> BaseLLMAdapter:
    # Returns the appropriate adapter instance based on interface_format
```

Sources: [llm_adapters.py:341-376]()

## Embedding Adapters

Embedding adapters convert text into vector representations used for knowledge retrieval and consistency checking.

### Base Embedding Adapter Interface

All embedding adapters implement the `BaseEmbeddingAdapter` abstract base class, which defines two methods:

- `embed_documents(texts: List[str]) -> List[List[float]]`: Converts multiple text documents into vector embeddings
- `embed_query(query: str) -> List[float]`: Converts a single query text into a vector embedding

```mermaid
classDiagram
    class BaseEmbeddingAdapter {
        <<abstract>>
        +embed_documents(texts: List[str]): List[List[float]]
        +embed_query(query: str): List[float]
    }
    
    class create_embedding_adapter {
        <<factory function>>
        +create_embedding_adapter(interface_format, api_key, base_url, model_name): BaseEmbeddingAdapter
    }
    
    create_embedding_adapter --> BaseEmbeddingAdapter: creates
```

Sources: [embedding_adapters.py:22-30](), [embedding_adapters.py:290-313]()

### Supported Embedding Providers

The system supports multiple embedding providers:

| Provider | Adapter Class | Description |
|----------|--------------|-------------|
| OpenAI | `OpenAIEmbeddingAdapter` | Adapter for OpenAI embedding models |
| Azure OpenAI | `AzureOpenAIEmbeddingAdapter` | Adapter for Azure-hosted OpenAI embedding models |
| Ollama | `OllamaEmbeddingAdapter` | Adapter for locally deployed embedding models via Ollama |
| ML Studio | `MLStudioEmbeddingAdapter` | Adapter for embedding models in ML Studio |
| Gemini | `GeminiEmbeddingAdapter` | Adapter for Google's Gemini embedding models |
| Silicon Flow | `SiliconFlowEmbeddingAdapter` | Adapter for Silicon Flow embedding services |

Sources: [embedding_adapters.py:32-288]()

### Embedding Adapter Factory

Similar to LLM adapters, the system uses a factory function `create_embedding_adapter()` to instantiate the appropriate embedding adapter:

```python
def create_embedding_adapter(
    interface_format: str,
    api_key: str,
    base_url: str,
    model_name: str
) -> BaseEmbeddingAdapter:
    # Returns the appropriate embedding adapter instance
```

Sources: [embedding_adapters.py:290-313]()

## Model Configuration UI

The application provides a user-friendly interface for configuring model settings through the Configuration tab.

```mermaid
graph TD
    subgraph "Configuration UI"
        ConfigTab["Configuration Tab"] --> LLMSettings["LLM Model Settings"]
        ConfigTab --> EmbeddingSettings["Embedding Settings"]
        
        LLMSettings --> APIKey["API Key"]
        LLMSettings --> BaseURL["Base URL"]
        LLMSettings --> InterfaceFormat["Interface Format"]
        LLMSettings --> ModelName["Model Name"]
        LLMSettings --> Temperature["Temperature"]
        LLMSettings --> MaxTokens["Max Tokens"]
        LLMSettings --> Timeout["Timeout"]
        LLMSettings --> TestButton["Test Configuration Button"]
        
        EmbeddingSettings --> EmbAPIKey["Embedding API Key"]
        EmbeddingSettings --> EmbFormat["Embedding Interface Format"]
        EmbeddingSettings --> EmbURL["Embedding Base URL"]
        EmbeddingSettings --> EmbModel["Embedding Model Name"]
        EmbeddingSettings --> RetrievalK["Retrieval Top-K"]
        EmbeddingSettings --> EmbTestButton["Test Embedding Button"]
    end
    
    subgraph "Configuration Storage"
        ConfigJSON["config.json"]
    end
    
    ConfigTab --> SaveConfig["Save Configuration"]
    ConfigTab --> LoadConfig["Load Configuration"]
    SaveConfig --> ConfigJSON
    ConfigJSON --> LoadConfig
    
    subgraph "Adapter Creation"
        CreateLLM["create_llm_adapter()"]
        CreateEmb["create_embedding_adapter()"]
    end
    
    LLMSettings --> CreateLLM
    EmbeddingSettings --> CreateEmb
```

Sources: [ui/config_tab.py:35-47](), [ui/config_tab.py:60-157](), [ui/config_tab.py:159-227]()

### LLM Configuration Options

The LLM configuration tab includes:

- **API Key**: Authentication key for the LLM service
- **Base URL**: Endpoint URL for the LLM API
- **Interface Format**: Selection of the LLM provider (OpenAI, Gemini, Ollama, etc.)
- **Model Name**: Name of the specific model to use
- **Temperature**: Controls randomness in generation (0.0-2.0)
- **Max Tokens**: Maximum tokens to generate in responses
- **Timeout**: Maximum time in seconds to wait for a response

Sources: [ui/config_tab.py:60-157](), [tooltips.py:4-21]()

### Embedding Configuration Options

The Embedding configuration tab includes:

- **API Key**: Authentication key for the embedding service
- **Interface Format**: Selection of the embedding provider
- **Base URL**: Endpoint URL for the embedding API
- **Model Name**: Name of the specific embedding model
- **Retrieval Top-K**: Number of results to retrieve during vector similarity search

Sources: [ui/config_tab.py:159-227](), [tooltips.py:21-25]()

### Configuration Persistence

The application allows saving and loading configurations through:

- `save_config_btn()`: Saves current configuration to config.json
- `load_config_btn()`: Loads configuration from config.json and applies it

This allows users to maintain different configurations for different model providers and easily switch between them.

Sources: [ui/config_tab.py:229-319]()

## Integration with Novel Generation Pipeline

The model adapters are integrated into the novel generation pipeline, handling all AI-related operations:

```mermaid
graph TB
    subgraph "Novel Generation Components"
        CoreSeed["Core Seed Generation"]
        CharacterDynamics["Character Dynamics"]
        WorldBuilding["World Building"]
        PlotArchitecture["Plot Architecture"]
        ChapterBlueprint["Chapter Blueprint"]
        ChapterGeneration["Chapter Generation"]
        ConsistencyCheck["Consistency Checking"]
        Finalization["Chapter Finalization"]
    end
    
    subgraph "Model Integration Layer"
        LLMAdapter["BaseLLMAdapter"]
        EmbeddingAdapter["BaseEmbeddingAdapter"]
    end
    
    subgraph "External Services"
        LLMProviders["LLM Providers (OpenAI, Gemini, etc.)"]
        EmbeddingProviders["Embedding Providers"]
    end
    
    CoreSeed --> LLMAdapter
    CharacterDynamics --> LLMAdapter
    WorldBuilding --> LLMAdapter
    PlotArchitecture --> LLMAdapter
    ChapterBlueprint --> LLMAdapter
    ChapterGeneration --> LLMAdapter
    
    ChapterGeneration --> EmbeddingAdapter
    ConsistencyCheck --> EmbeddingAdapter
    Finalization --> EmbeddingAdapter
    
    LLMAdapter --> LLMProviders
    EmbeddingAdapter --> EmbeddingProviders
```

Sources: [llm_adapters.py:33-39](), [embedding_adapters.py:22-30]()

## Extending with New Model Providers

The adapter pattern makes it straightforward to add support for new AI model providers:

1. Create a new class that inherits from `BaseLLMAdapter` or `BaseEmbeddingAdapter`
2. Implement the required methods (`invoke()` for LLMs, `embed_documents()` and `embed_query()` for embeddings)
3. Add the new adapter to the respective factory function (`create_llm_adapter()` or `create_embedding_adapter()`)
4. Update the UI configuration options to include the new provider

The system's modular design ensures that new providers can be added without modifying the core novel generation logic.

Sources: [llm_adapters.py:341-376](), [embedding_adapters.py:290-313]()

## Required Dependencies

The model integration layer requires several Python packages:

- `openai`: For OpenAI API integration
- `google-generativeai`: For Google Gemini API integration
- `azure-ai-inference`: For Azure AI integration
- `langchain-openai`: For OpenAI and Azure OpenAI integration via LangChain
- `requests`: For making HTTP requests to APIs

These dependencies are listed in the project's requirements.txt file.

Sources: [requirements.txt:55-64]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- consistency_checker.py
- novel_generator/architecture.py
- novel_generator/blueprint.py
- novel_generator/chapter.py
- novel_generator/common.py

</details>



This document details the core generation components that power the novel creation process in the AI Novel Generator system. It covers the key modules that work together to create a coherent, structured novel from initial concept through chapter generation. For information about the language model integration, see [Model Integration](#2.2), and for the user interface details, see [User Interface](#2.1).

## Core Components Overview

The novel generation process is driven by four primary components that handle different aspects of the creative pipeline:

```mermaid
flowchart TD
    subgraph "Core Components"
        direction TB
        AG["Architecture Generator"] --> BG["Blueprint Generator"]
        BG --> CG["Chapter Generator"]
        CG --> CC["Consistency Checker"]
        CC -- "Issues Found" --> CG
        CC -- "No Issues" --> CT["Chapter Finalization"]
    end
    
    US["User Specifications\n(Topic, Genre, etc.)"] --> AG
    
    CT --> FS["Final Story"]
    
    subgraph "Supporting Systems"
        LLM["LLM Adapters"]
        VS["Vector Store"]
        PS["Prompt System"]
    end
    
    AG <--> LLM
    BG <--> LLM
    CG <--> LLM
    CC <--> LLM
    CG <--> VS
    AG <--> PS
    BG <--> PS
    CG <--> PS
    CC <--> PS
```

Sources: [novel_generator/architecture.py](), [novel_generator/blueprint.py](), [novel_generator/chapter.py](), [consistency_checker.py]()

## Architecture Generator

The Architecture Generator establishes the foundational elements of the novel, creating a consistent framework upon which all subsequent generation will be based.

### Process Flow

```mermaid
flowchart TD
    Start([Start]) --> CoreSeed["Generate Core Seed"]
    CoreSeed --> CharDyn["Generate Character Dynamics"]
    CharDyn --> CharState["Initialize Character State"]
    CharState --> WorldBuild["Generate World Building"]
    WorldBuild --> PlotArch["Generate Plot Architecture"]
    PlotArch --> End([Complete Architecture])
    
    subgraph "Novel_architecture_generate Function"
        CoreSeed
        CharDyn
        CharState
        WorldBuild
        PlotArch
    end
```

Sources: [novel_generator/architecture.py:48-202]()

### Key Components and Functions

| Component | Function | Purpose |
|-----------|----------|---------|
| Core Seed Generator | `Novel_architecture_generate()` (Step 1) | Generates the fundamental concept and theme of the novel based on topic, genre, and user guidance |
| Character Dynamics Generator | `Novel_architecture_generate()` (Step 2) | Creates the character roster with personalities, motivations, and relationships |
| Character State Initializer | `Novel_architecture_generate()` (Steps 2-3) | Establishes initial character states for tracking throughout the novel |
| World Building Generator | `Novel_architecture_generate()` (Step 3) | Develops the setting, rules, and environment of the story world |
| Plot Architecture Generator | `Novel_architecture_generate()` (Step 4) | Creates the three-act structure and overall plot trajectory |

Sources: [novel_generator/architecture.py:88-173]()

### Data Artifacts

The Architecture Generator produces several important artifacts:

1. **Novel_architecture.txt** - A comprehensive document containing all architectural elements
2. **character_state.txt** - Tracks the state and development of characters
3. **partial_architecture.json** - (Temporary) Stores partial results during generation to enable resumption if interrupted

Sources: [novel_generator/architecture.py:180-201]()

## Blueprint Generator

The Blueprint Generator transforms the novel architecture into a detailed chapter-by-chapter outline, creating a structured plan for the entire novel.

### Process Flow

```mermaid
flowchart TD
    Start([Start]) --> CheckArch["Check for Architecture"]
    CheckArch -- "Missing" --> Error([Error: Missing Architecture])
    CheckArch -- "Present" --> CheckExisting["Check for Existing Blueprint"]
    
    CheckExisting -- "None" --> CalcChunks["Calculate Chunk Size"]
    CalcChunks --> CheckSize{"Chunk Size >= Chapter Count?"}
    CheckSize -- "Yes" --> GenerateFull["Generate Full Blueprint"]
    CheckSize -- "No" --> InitChunked["Initialize Chunked Generation"]
    InitChunked --> ChunkLoop["Generate Chapter Chunk"]
    ChunkLoop --> UpdateBlueprint["Update Blueprint File"]
    UpdateBlueprint --> CheckMore{"More Chunks?"}
    CheckMore -- "Yes" --> ChunkLoop
    CheckMore -- "No" --> End
    
    CheckExisting -- "Exists" --> ResumePoint["Find Resume Point"]
    ResumePoint --> ChunkLoop
    
    GenerateFull --> SaveBlueprint["Save Blueprint"]
    SaveBlueprint --> End([Complete Blueprint])
    
    subgraph "Chapter_blueprint_generate Function"
        CheckArch
        CheckExisting
        CalcChunks
        CheckSize
        GenerateFull
        InitChunked
        ChunkLoop
        UpdateBlueprint
        CheckMore
        ResumePoint
        SaveBlueprint
    end
```

Sources: [novel_generator/blueprint.py:44-173]()

### Key Features

1. **Chunking Strategy**: For longer novels, the blueprints are generated in manageable chunks to avoid token limitations
   ```python
   chunk_size = compute_chunk_size(number_of_chapters, max_tokens)
   ```

2. **Resume Capability**: Can resume blueprint generation if previously interrupted
   ```python
   if existing_blueprint:
       # Find max existing chapter number and resume from there
       current_start = max_existing_chap + 1
   ```

3. **Blueprint Limiting**: Prevents context window overflow by limiting previous chapter information
   ```python
   limited_blueprint = limit_chapter_blueprint(final_blueprint, 100)
   ```

Sources: [novel_generator/blueprint.py:14-42](), [novel_generator/blueprint.py:93-126]()

### Output Format

The Blueprint Generator produces `Novel_directory.txt`, containing detailed metadata for each chapter:

```
第1章：《章节标题》
- 章节定位：引入章节/高潮章节/转折章节等
- 核心作用：介绍主角/推进剧情/埋设伏笔等
- 主要人物：角色A，角色B
- 关键道具：某物品
- 场景地点：某地点
- 伏笔设计：预示后文的线索
- 悬念密度：高/中/低
- 转折程度：★☆☆☆☆ 至 ★★★★★
- 章节简述：本章节的具体内容概要
```

Sources: [novel_generator/chapter.py:136-163]()

## Chapter Generator

The Chapter Generator produces the actual content of each chapter, building upon the architecture and blueprint while maintaining internal consistency.

### Process Flow

```mermaid
flowchart TD
    Start([Start]) --> IsFirst{"Is First Chapter?"}
    
    IsFirst -- "Yes" --> FirstPrompt["Create First Chapter Prompt"]
    IsFirst -- "No" --> GetPreChap["Get Previous Chapters"]
    GetPreChap --> SummarizeChap["Summarize Recent Chapters"]
    SummarizeChap --> SearchKnowledge["Generate Search Keywords"]
    SearchKnowledge --> RetrieveContext["Retrieve Relevant Context"]
    RetrieveContext --> FilterKnowledge["Filter Knowledge"]
    FilterKnowledge --> NextPrompt["Create Next Chapter Prompt"]
    
    FirstPrompt --> InvokeLLM["Invoke LLM"]
    NextPrompt --> InvokeLLM
    
    InvokeLLM --> SaveChapter["Save Chapter Draft"]
    SaveChapter --> End([Chapter Draft Complete])
    
    subgraph "generate_chapter_draft Function"
        IsFirst
        FirstPrompt
        GetPreChap
        SummarizeChap
        SearchKnowledge
        RetrieveContext
        FilterKnowledge
        NextPrompt
        InvokeLLM
        SaveChapter
    end
```

Sources: [novel_generator/chapter.py:513-585]()

### Knowledge Retrieval System

A critical part of the Chapter Generator is its knowledge retrieval and processing pipeline:

```mermaid
flowchart TD
    Start([Start]) --> GenKeywords["Generate Search Keywords"]
    GenKeywords --> ParseKeywords["Parse Keywords"]
    ParseKeywords --> VectorRetrieval["Vector Database Retrieval"]
    VectorRetrieval --> ApplyRules["Apply Content Rules"]
    ApplyRules --> FilterKnowledge["Knowledge Filtering"]
    FilterKnowledge --> End([Filtered Context])
    
    subgraph "Knowledge Components"
        direction TB
        GenKeywords["knowledge_search_prompt"]
        ParseKeywords["parse_search_keywords()"]
        VectorRetrieval["get_relevant_context_from_vector_store()"]
        ApplyRules["apply_content_rules()"]
        FilterKnowledge["get_filtered_knowledge_context()"]
    end
```

Sources: [novel_generator/chapter.py:215-271](), [novel_generator/chapter.py:379-480]()

### Key Features

1. **Chapter Context Awareness**: Different handling for first chapter vs. subsequent chapters
   ```python
   if novel_number == 1:
       return first_chapter_draft_prompt.format(...)
   ```

2. **Recent Chapter Summarization**: Creates concise summaries of previous chapters to maintain context
   ```python
   short_summary = summarize_recent_chapters(...)
   ```

3. **Content Rules**: Implements rules to prevent repetition and ensure stylistic consistency
   ```python
   processed_contexts = apply_content_rules(all_contexts, novel_number)
   ```

4. **Knowledge Integration**: Selectively incorporates relevant information from previous chapters
   ```python
   filtered_context = get_filtered_knowledge_context(...)
   ```

Sources: [novel_generator/chapter.py:272-511]()

## Consistency Checker

The Consistency Checker validates that newly generated content remains coherent with the established narrative elements.

### Process Flow

```mermaid
flowchart TD
    Start([Start]) --> Input["Receive Inputs:\n- Novel Setting\n- Character State\n- Global Summary\n- Chapter Text\n- Plot Arcs"]
    Input --> CompilePrompt["Compile Consistency Prompt"]
    CompilePrompt --> InvokeLLM["Invoke LLM"]
    InvokeLLM --> AnalyzeResponse["Analyze Response"]
    AnalyzeResponse --> DecideAction{"Issues Found?"}
    DecideAction -- "Yes" --> ReturnIssues["Return Detailed Issues"]
    DecideAction -- "No" --> ReturnConfirmation["Return 'No Conflicts'"]
    ReturnIssues --> End([End])
    ReturnConfirmation --> End
    
    subgraph "check_consistency Function"
        Input
        CompilePrompt
        InvokeLLM
        AnalyzeResponse
        DecideAction
        ReturnIssues
        ReturnConfirmation
    end
```

Sources: [consistency_checker.py:26-72]()

### Consistency Check Parameters

The consistency checker evaluates several aspects of narrative coherence:

| Parameter | Description | Source |
|-----------|-------------|--------|
| Novel Setting | Core world-building and rules established in the architecture | `Novel_architecture.txt` |
| Character State | Current state, development, and situation of all characters | `character_state.txt` |
| Global Summary | Accumulated summary of the story so far | `global_summary.txt` |
| Plot Arcs | Ongoing plot threads and unresolved conflicts | Optional input parameter |
| Chapter Text | The newly generated chapter content to be verified | Current chapter draft |

Sources: [consistency_checker.py:6-24]()

## Common Utilities

The system includes several utility functions that support the core components:

```mermaid
flowchart LR
    subgraph "Common Utilities"
        direction TB
        Retry["call_with_retry()"]
        Clean["remove_think_tags()"]
        Invoke["invoke_with_cleaning()"]
        Debug["debug_log()"]
    end
    
    Components["Core Components"] --> Invoke
    Invoke --> Retry
    Invoke --> Clean
    Invoke --> Debug
    Retry --> External["External LLM Services"]
```

Sources: [novel_generator/common.py:11-76]()

### Key Utility Functions

| Function | Purpose | Implementation Details |
|----------|---------|------------------------|
| `call_with_retry()` | Provides retry logic for external API calls | Configurable max retries, sleep time, and fallback return values |
| `remove_think_tags()` | Cleans LLM outputs of thinking markup | Uses regex to remove `` tags |
| `invoke_with_cleaning()` | Standardized LLM invocation with error handling | Combines LLM calling, error handling, and response cleaning |
| `debug_log()` | Logs prompts and responses for debugging | Formats logs with clear separators for readability |

Sources: [novel_generator/common.py:11-76]()

## Integration Flow

The following diagram shows how the core components integrate to form the complete novel generation pipeline:

```mermaid
flowchart TB
    Start([Start]) --> ArchGen["Novel_architecture_generate()"]
    ArchGen --> BlueprintGen["Chapter_blueprint_generate()"]
    
    BlueprintGen --> ChapterLoop{{"For each chapter"}}
    
    ChapterLoop --> BuildPrompt["build_chapter_prompt()"]
    BuildPrompt --> GenChapter["generate_chapter_draft()"]
    GenChapter --> CheckConsistency["check_consistency()"]
    CheckConsistency --> IsConsistent{"Is Consistent?"}
    
    IsConsistent -- "No" --> EditChapter["Edit Chapter (Manual/Auto)"]
    EditChapter --> CheckConsistency
    
    IsConsistent -- "Yes" --> UpdateState["Update Character State\nand Global Summary"]
    UpdateState --> UpdateVectorStore["Add to Vector Store"]
    UpdateVectorStore --> ChapterLoop
    
    ChapterLoop --> FinalNovel([Complete Novel])
    
    subgraph "Files and Artifacts"
        F1["Novel_architecture.txt"]
        F2["Novel_directory.txt"]
        F3["character_state.txt"]
        F4["global_summary.txt"]
        F5["chapters/*.txt"]
    end
    
    ArchGen --> F1
    ArchGen --> F3
    BlueprintGen --> F2
    UpdateState --> F3
    UpdateState --> F4
    GenChapter --> F5
```

Sources: [novel_generator/architecture.py](), [novel_generator/blueprint.py](), [novel_generator/chapter.py](), [consistency_checker.py]()

## Component Interaction with Prompt System

Each core component relies on specialized prompts that guide the LLM's output:

| Component | Key Prompt Templates | Purpose |
|-----------|---------------------|---------|
| Architecture Generator | `core_seed_prompt`, `character_dynamics_prompt`, `world_building_prompt`, `plot_architecture_prompt` | Define novel foundations |
| Blueprint Generator | `chapter_blueprint_prompt`, `chunked_chapter_blueprint_prompt` | Create chapter outlines |
| Chapter Generator | `first_chapter_draft_prompt`, `next_chapter_draft_prompt`, `knowledge_search_prompt`, `knowledge_filter_prompt` | Generate chapter content |
| Consistency Checker | `CONSISTENCY_PROMPT` | Verify narrative coherence |

Sources: [novel_generator/architecture.py:12-18](), [novel_generator/blueprint.py:11-12](), [novel_generator/chapter.py:10-17](), [consistency_checker.py:6-24]()

For more details on the prompt definitions and design patterns, see [Prompt System](#3).

---

# Page: Prompt System

# Prompt System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- prompt_definitions.py

</details>



The Prompt System is the core mechanism that guides the AI Novel Generator's content creation processes. This system consists of a structured collection of carefully engineered prompts that drive each phase of novel generation, from initial concept development to chapter drafting and consistency management. For information about the overall novel generation process, see [Novel Generation Process](#4).

## System Overview

The AI Novel Generator employs a sophisticated prompt architecture designed around narrative theory principles, including the Snowflake Writing Method, character arc theory, and suspense modeling. Each prompt is crafted to elicit specific types of content from the Large Language Model (LLM), ensuring that the generated novel follows a coherent structure while maintaining narrative quality.

```mermaid
flowchart TD
    subgraph "Prompt System Overview"
        direction TB
        Novel["Novel Generation"]
        ArchPrompts["Architecture Prompts"]
        BlueprintPrompts["Blueprint Prompts"]
        ContentPrompts["Content Generation Prompts"]
        ContextPrompts["Context Management Prompts"]
        KnowledgePrompts["Knowledge Management Prompts"]
        
        Novel --> ArchPrompts
        Novel --> BlueprintPrompts
        Novel --> ContentPrompts
        Novel --> ContextPrompts
        Novel --> KnowledgePrompts
        
        ArchPrompts --> CoreSeed["Core Seed Prompt"]
        ArchPrompts --> Characters["Character Dynamics Prompt"]
        ArchPrompts --> World["World Building Prompt"]
        ArchPrompts --> Plot["Plot Architecture Prompt"]
        
        BlueprintPrompts --> ChapterBlueprint["Chapter Blueprint Prompt"]
        BlueprintPrompts --> ChunkChapterBlueprint["Chunked Chapter Blueprint Prompt"]
        
        ContentPrompts --> FirstChapter["First Chapter Draft Prompt"]
        ContentPrompts --> NextChapter["Next Chapter Draft Prompt"]
        
        ContextPrompts --> Summary["Summary Prompt"]
        ContextPrompts --> CharState["Character State Prompts"]
        
        KnowledgePrompts --> SummarizeRecent["Summarize Recent Chapters"]
        KnowledgePrompts --> KnowledgeSearch["Knowledge Search Prompt"]
        KnowledgePrompts --> KnowledgeFilter["Knowledge Filter Prompt"]
    end
```

Sources: [prompt_definitions.py:4-8](), [prompt_definitions.py:160-624]()

## Prompt Categories

The prompts are organized into five functional categories:

1. **Novel Architecture Generation Prompts** - Establish the foundational elements of the novel
2. **Chapter Blueprint Generation Prompts** - Create detailed chapter outlines
3. **Chapter Content Generation Prompts** - Generate actual chapter content
4. **Context Management Prompts** - Maintain narrative consistency
5. **Knowledge Management Prompts** - Handle retrieval and filtering of relevant knowledge

```mermaid
classDiagram
    class "PromptSystem" {
        +Set of specialized prompts
        +Process flow control
        +Template interpolation
    }
    
    class "NovelArchitecturePrompts" {
        +CoreSeedPrompt
        +CharacterDynamicsPrompt
        +WorldBuildingPrompt
        +PlotArchitecturePrompt
    }
    
    class "BlueprintPrompts" {
        +ChapterBlueprintPrompt
        +ChunkedChapterBlueprintPrompt
    }
    
    class "ContentPrompts" {
        +FirstChapterDraftPrompt
        +NextChapterDraftPrompt
        +CharacterImportPrompt
    }
    
    class "ContextPrompts" {
        +SummaryPrompt
        +CreateCharacterStatePrompt
        +UpdateCharacterStatePrompt
    }
    
    class "KnowledgePrompts" {
        +SummarizeRecentChaptersPrompt
        +KnowledgeSearchPrompt
        +KnowledgeFilterPrompt
    }
    
    "PromptSystem" --> "NovelArchitecturePrompts"
    "PromptSystem" --> "BlueprintPrompts"
    "PromptSystem" --> "ContentPrompts"
    "PromptSystem" --> "ContextPrompts"
    "PromptSystem" --> "KnowledgePrompts"
```

Sources: [prompt_definitions.py:10-665]()

## Novel Architecture Generation Prompts

These prompts establish the foundational elements of the novel through a progressive, layered approach inspired by the Snowflake Writing Method.

### Core Seed Prompt

The Core Seed Prompt generates the fundamental concept for the novel, establishing its essence in a concise format.

**Purpose**: Create a single-sentence formula that captures the story's core conflict and stakes.

**Variables**: `topic`, `genre`, `number_of_chapters`, `word_number`

```
"When [protagonist] encounters [core event], they must [critical action], or else [disastrous consequence]; meanwhile, [hidden larger crisis] is developing."
```

Sources: [prompt_definitions.py:160-177]()

### Character Dynamics Prompt

Creates the character system with detailed attributes and relationships based on character arc theory.

**Purpose**: Design 3-6 core characters with dynamic growth potential and interconnected relationships.

**Variables**: `user_guidance`, `core_seed`

**Key Components**:
- Character traits (background, appearance, profession)
- Core driving force triangle (surface pursuit, deep desire, soul need)
- Character arc design (initial state → trigger event → cognitive dissonance → transformation point → final state)
- Relationship conflict web (relationships, value conflicts, cooperation points, betrayal possibilities)

Sources: [prompt_definitions.py:179-206]()

### World Building Prompt

Creates the novel's setting through a three-dimensional interwoven approach.

**Purpose**: Build a comprehensive world that supports the narrative's central conflicts.

**Variables**: `user_guidance`, `core_seed`

**Dimensions**:
- Physical dimension (spatial structure, timeline, rule systems)
- Social dimension (power structures, cultural taboos, economic lifelines)
- Metaphorical dimension (visual symbol systems, environmental reflections, architectural implications)

Sources: [prompt_definitions.py:208-234]()

### Plot Architecture Prompt

Designs the overall plot structure using a three-act suspense model.

**Purpose**: Create a coherent plot structure with escalating tension and strategic turning points.

**Variables**: `user_guidance`, `core_seed`, `character_dynamics`, `world_building`

**Structure**:
- Act One (Trigger): Normal state anomalies, story introduction, catalyst event, misguided reaction
- Act Two (Confrontation): Plot escalation, dual pressures, false victory, soul dark night
- Act Three (Resolution): Cost manifestation, nested twists, aftermath

Sources: [prompt_definitions.py:236-264]()

## Chapter Blueprint Generation Prompts

These prompts create detailed chapter outlines that guide the actual content generation.

```mermaid
graph TD
    subgraph "Chapter Blueprint Generation"
        ChapterBlueprint["Chapter Blueprint Prompt"] -->|Full Generation| CompleteOutline["Complete Chapter Outline"]
        ChunkBlueprint["Chunked Chapter Blueprint"] -->|Partial Generation| PartialOutline["Partial Chapter Outline"]
        PartialOutline -->|Iterative Process| CompleteOutline
    end
    
    CompleteOutline --> ChapterMetadata["Chapter Metadata"]
    ChapterMetadata -->|Contains| Role["Chapter Role"]
    ChapterMetadata -->|Contains| Purpose["Core Purpose"]
    ChapterMetadata -->|Contains| SuspenseLevel["Suspense Density"]
    ChapterMetadata -->|Contains| Foreshadowing["Foreshadowing Operations"]
    ChapterMetadata -->|Contains| TwistLevel["Cognitive Twist Level"]
    ChapterMetadata -->|Contains| Summary["Chapter Summary"]
```

Sources: [prompt_definitions.py:266-358]()

### Chapter Blueprint Prompt

Creates detailed chapter outlines for the entire novel or a significant portion of it.

**Purpose**: Design chapter-by-chapter structures with specific narrative goals, suspense elements, and transitions.

**Variables**: `user_guidance`, `novel_architecture`, `number_of_chapters`

**Output Format** (for each chapter):
- Chapter number and title
- Chapter positioning (character/event/theme focus)
- Core function (progression/turning point/revelation)
- Suspense density (compact/gradual/explosive)
- Foreshadowing operations (planting/reinforcing/payoff)
- Cognitive twist level (1-5 scale)
- Chapter summary (one-sentence concept)

Sources: [prompt_definitions.py:266-309]()

### Chunked Chapter Blueprint Prompt

A variant of the chapter blueprint prompt designed for generating chapter outlines in smaller batches.

**Purpose**: Create chapter outlines for a specific range when generating the full outline at once is impractical.

**Additional Variables**: `chapter_list` (existing chapters), `n` (start chapter), `m` (end chapter)

Sources: [prompt_definitions.py:311-358]()

## Chapter Content Generation Prompts

These prompts handle the actual generation of chapter content based on outlines and context.

```mermaid
flowchart TD
    subgraph "Chapter Generation Process"
        direction TB
        FirstChapter["First Chapter Prompt"] -->|Initial Chapter| Ch1["Chapter 1"]
        Ch1 -->|Context for| NextChapter["Next Chapter Prompt"]
        NextChapter -->|Subsequent Chapters| ChN["Chapter N"]
        
        subgraph "Chapter Prompt Inputs"
            direction TB
            Blueprint["Chapter Blueprint"]
            UserGuidance["User Guidance"]
            PreviousContext["Previous Context"]
            Characters["Character States"]
            Knowledge["Filtered Knowledge"]
            
            Blueprint --> NextChapter
            UserGuidance --> NextChapter
            PreviousContext --> NextChapter
            Characters --> NextChapter
            Knowledge --> NextChapter
        end
    end
```

Sources: [prompt_definitions.py:493-624]()

### First Chapter Draft Prompt

Special prompt designed specifically for generating the first chapter.

**Purpose**: Create the opening chapter with minimal context but strong establishment of key elements.

**Variables**: `novel_number`, `chapter_title`, `chapter_role`, `chapter_purpose`, `suspense_level`, `foreshadowing`, `plot_twist_level`, `chapter_summary`, `characters_involved`, `key_items`, `scene_location`, `time_constraint`, `novel_setting`, `word_number`, `user_guidance`

**Scene Requirements**:
- Dialog scenes with subtext conflicts
- Action scenes with sensory details
- Psychological scenes showing cognitive dissonance
- Environmental scenes with perspective shifts

Sources: [prompt_definitions.py:493-538]()

### Next Chapter Draft Prompt

Generates content for subsequent chapters with full context from previous chapters.

**Purpose**: Create chapter content that maintains consistency with the developing narrative.

**Additional Variables**: `global_summary`, `previous_chapter_excerpt`, `character_state`, `short_summary`, `filtered_context`, and next chapter information

**Knowledge Application Rules**:
- Content prioritization (writing techniques, setting materials, prohibited items)
- Usage limitations (no direct copying, narrative rhythm reference, character reaction continuity)
- Conflict detection (similarity thresholds and required adjustments)

Sources: [prompt_definitions.py:540-624]()

## Context Management Prompts

These prompts maintain narrative context and character states throughout the novel generation process.

```mermaid
graph TD
    subgraph "Context Management System"
        NewChapter["New Chapter Content"]
        
        NewChapter -->|Updates| SummaryPrompt["Summary Prompt"]
        NewChapter -->|Updates| CharacterPrompt["Character State Prompt"]
        
        SummaryPrompt -->|Generates| GlobalSummary["Global Summary"]
        CharacterPrompt -->|Initial Creation| CreateState["Create Character State"]
        CharacterPrompt -->|Ongoing Updates| UpdateState["Update Character State"]
        
        GlobalSummary -->|Input for| NextGeneration["Next Chapter Generation"]
        CreateState --> CharacterStates["Character States Document"]
        UpdateState -->|Modifies| CharacterStates
        CharacterStates -->|Input for| NextGeneration
    end
```

Sources: [prompt_definitions.py:360-488]()

### Summary Prompt

Updates the global novel summary after each new chapter is generated.

**Purpose**: Maintain an up-to-date summary of the entire novel for context in future chapter generation.

**Variables**: `chapter_text`, `global_summary`

**Requirements**:
- Retain important existing information
- Integrate new plot points
- Maintain objectivity and coherence
- Control word count (≤2000 words)

Sources: [prompt_definitions.py:360-376]()

### Character State Prompts

Two related prompts that create and update character information:

#### Create Character State Prompt
Generates initial character state documentation.

**Purpose**: Establish baseline character tracking.

**Variables**: `character_dynamics`

#### Update Character State Prompt
Updates character states after each chapter.

**Purpose**: Keep character information current as the story progresses.

**Variables**: `chapter_text`, `old_state`

**Structure** (for both):
- Items (possessions with descriptions)
- Abilities (skills and capabilities)
- Status (physical and psychological conditions)
- Relationship network (connections to other characters)
- Triggered events (significant events affecting the character)

Sources: [prompt_definitions.py:379-488]()

## Knowledge Management Prompts

These prompts handle the retrieval, summarization, and filtering of knowledge for maintaining consistency and enriching content.

```mermaid
flowchart TD
    subgraph "Knowledge Management System"
        direction TB
        ChapterGeneration["Chapter Generation Requirement"] --> SummarizePrompt["Summarize Recent Chapters Prompt"]
        ChapterGeneration --> SearchPrompt["Knowledge Search Prompt"]
        
        SummarizePrompt --> CurrentSummary["Current Chapter Summary"]
        SearchPrompt --> SearchKeywords["Search Keywords"]
        
        SearchKeywords --> KnowledgeRetrieval["Vector Store Retrieval"]
        KnowledgeRetrieval --> RawKnowledge["Raw Knowledge Results"]
        
        RawKnowledge --> FilterPrompt["Knowledge Filter Prompt"]
        FilterPrompt --> FilteredKnowledge["Filtered Knowledge"]
        
        CurrentSummary --> ChapterPrompt["Chapter Draft Prompt"]
        FilteredKnowledge --> ChapterPrompt
    end
```

Sources: [prompt_definitions.py:10-158]()

### Summarize Recent Chapters Prompt

Creates a focused summary of recent content to provide immediate context.

**Purpose**: Generate a concise summary of recent chapters for integration into the writing process.

**Variables**: Various chapter information including `combined_text` (previous chapters), current chapter details, and next chapter information

**Process**:
1. Context analysis of previous chapters
2. Extraction of continuity elements
3. Current chapter summary generation following specific rules

Sources: [prompt_definitions.py:10-58]()

### Knowledge Search Prompt

Generates relevant search keywords for retrieving contextual information.

**Purpose**: Create optimized query terms for the vector database.

**Variables**: Chapter metadata including `chapter_number`, `chapter_title`, `characters_involved`, `key_items`, `scene_location`, etc.

**Keyword Generation Rules**:
- Combination logic (entity+attribute, event+consequence, location+feature)
- Prioritization (user guidance, core chapter elements, extended concepts)
- Filtering mechanisms (abstraction level, repetition avoidance)

Sources: [prompt_definitions.py:60-109]()

### Knowledge Filter Prompt

Filters and organizes retrieved knowledge for relevance and usability.

**Purpose**: Refine raw search results into actionable writing content.

**Variables**: `retrieved_texts`, `chapter_info`

**Filtering Process**:
1. Conflict detection (duplication and contradiction identification)
2. Value assessment (marking key and secondary value points)
3. Structural reorganization (categorizing by content type and use case)

Sources: [prompt_definitions.py:111-158]()

## Prompt Workflow Integration

The prompt system integrates with the larger novel generation process through a sequential workflow:

```mermaid
flowchart TD
    Start["Start Novel Generation"] --> CoreSeed["Core Seed Prompt"]
    CoreSeed --> Characters["Character Dynamics Prompt"]
    Characters --> World["World Building Prompt"]
    World --> Plot["Plot Architecture Prompt"]
    Plot --> ChapterBlueprint["Chapter Blueprint Prompt"]
    
    ChapterBlueprint --> FirstChapter["First Chapter Draft Prompt"]
    FirstChapter --> ChapterLoop
    
    subgraph ChapterLoop["Chapter Generation Loop"]
        direction TB
        Summary["Update Summary Prompt"] --> CharState["Update Character State Prompt"]
        CharState --> RecentSummary["Summarize Recent Chapters"]
        RecentSummary --> Search["Knowledge Search Prompt"]
        Search --> Filter["Knowledge Filter Prompt"]
        Filter --> NextChapter["Next Chapter Draft Prompt"]
        NextChapter --> Summary
    end
    
    ChapterLoop --> End["Complete Novel"]
```

Sources: [prompt_definitions.py:4-8](), [prompt_definitions.py:160-624]()

## Technical Implementation

Within the codebase, the prompt system is implemented as string templates in `prompt_definitions.py`. Each prompt is defined as a multiline string with placeholders that are populated with relevant data during the novel generation process.

### Prompt Variable Interpolation

The system uses Python's string formatting to insert variables into prompts:

```python
formatted_prompt = core_seed_prompt.format(
    topic=user_topic,
    genre=user_genre,
    number_of_chapters=chapter_count,
    word_number=words_per_chapter
)
```

Variables are denoted by curly braces (`{variable_name}`) in the prompt templates and are replaced with actual values during runtime.

Sources: [prompt_definitions.py:160-177]() (example template structure)

## Conclusion

The Prompt System is the foundation of the AI Novel Generator, providing structured guidance to the LLM at each stage of the novel creation process. By carefully designing prompts that incorporate narrative theory and writing techniques, the system achieves coherent, engaging, and consistent novel generation that maintains quality across chapters.

---

# Page: Novel Generation Process

# Novel Generation Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- ui/generation_handlers.py
- ui/main_window.py

</details>



This document provides a comprehensive walkthrough of the end-to-end novel generation process in the AI Novel Generator system. It explains the technical implementation details of how the system generates novels from initial concept to final chapters, including the data flow between components and integration with AI models.

For more detailed information about individual stages, see the related wiki pages:
- [Novel Architecture Generation](#4.1)
- [Chapter Blueprint Generation](#4.2)
- [Chapter Generation](#4.3)
- [Chapter Finalization and Consistency](#4.4)

## Process Overview

The novel generation process follows a sequential multi-stage pipeline that ensures narrative coherence, character consistency, and structural integrity throughout a novel's creation.

**Generation Pipeline Diagram**
```mermaid
flowchart TD
    Start([Start]) --> Configure["Configure System
    (Set LLM, Embedding, Topic, etc.)"]
    Configure --> GenerateArch["Novel_architecture_generate()
    (Create novel foundation)"]
    GenerateArch --> GenerateBlueprint["Chapter_blueprint_generate()
    (Create chapter outlines)"]
    GenerateBlueprint --> ChapterLoop{"For Each Chapter"}
    
    ChapterLoop --> GenerateChapter["generate_chapter_draft()
    (Create chapter content)"]
    GenerateChapter --> EditChapter["User Edit (Optional)
    (Modify chapter content)"]
    EditChapter --> CheckConsistency["check_consistency()
    (Ensure narrative coherence)"]
    CheckConsistency --> |"Issues Found"| EditChapter
    CheckConsistency --> |"No Issues"| FinalizeChapter["finalize_chapter()
    (Update state & embeddings)"]
    FinalizeChapter --> |"More Chapters"| ChapterLoop
    FinalizeChapter --> |"All Chapters Done"| Complete([Complete Novel])
```

Sources: [ui/generation_handlers.py:21-113, 115-300, 302-384, 386-432](), [README.md:27-212]()

## Key Files and Components

The novel generation process involves several key files and components:

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| User Interface | Handles user input and displays generation progress | `ui/main_window.py`, `ui/generation_handlers.py` |
| Core Generation | Implements the generation logic for each stage | `novel_generator.py` |
| Consistency Checker | Validates narrative coherence | `consistency_checker.py` |
| Model Adapters | Interfaces with various LLM and embedding models | `llm_adapters.py`, `embedding_adapters.py` |
| File Storage | Manages novel artifacts and state | `utils.py` |
| Vector Database | Stores embeddings for semantic retrieval | `vectorstore/` directory |

Sources: [README.md:86-101]()

## Stage 1: Novel Architecture Generation

The first stage creates the foundational architecture of the novel through a multi-step process that establishes the narrative framework.

**Novel Architecture Generation Flow**
```mermaid
graph TD
    subgraph "Input Parameters"
        topic["Topic (story premise)"]
        genre["Genre (literary category)"]
        chapCount["Number of Chapters"]
        wordNum["Words per Chapter"]
        userGuide["User Guidance (optional)"]
    end

    subgraph "Novel_architecture_generate()"
        archGen["Architecture Generator"]
        
        coreSeed["1. Generate Core Seed 
        (central premise)"]
        
        charDynamics["2. Generate Character Dynamics
        (character arcs model)"]
        
        worldBuild["3. Generate World Building
        (dimensional weaving)"]
        
        plotArch["4. Generate Plot Architecture
        (three-act suspense)"]
    end

    topic --> archGen
    genre --> archGen
    chapCount --> archGen
    wordNum --> archGen
    userGuide --> archGen
    
    archGen --> coreSeed
    coreSeed --> charDynamics
    charDynamics --> worldBuild
    worldBuild --> plotArch
    
    plotArch --> novelSetting["Novel_setting.txt
    (comprehensive novel framework)"]
```

The architecture generation is implemented in the `Novel_architecture_generate()` function, which creates a cohesive narrative foundation by:

1. Generating a core seed that defines the central premise
2. Creating character dynamics with defined relationships
3. Developing a world-building matrix with interconnected dimensions
4. Designing a plot architecture following three-act structure principles

This stage produces a comprehensive `Novel_setting.txt` file containing all foundational elements of the novel.

Sources: [ui/generation_handlers.py:21-71](), [README.md:172-183]()

## Stage 2: Chapter Blueprint Generation

After establishing the novel's architecture, the system generates detailed outlines for each chapter.

**Chapter Blueprint Generation Flow**
```mermaid
graph TD
    subgraph "Inputs"
        novelSetting["Novel_setting.txt"]
        chapCount["Number of Chapters"]
        userGuide["User Guidance"]
    end
    
    subgraph "Chapter_blueprint_generate()"
        blueprintGen["Blueprint Generator"]
        
        titleGen["Generate Chapter Titles"]
        synopsisGen["Generate Chapter Synopses"]
        paceDesign["Design Pacing Structure
        (suspense rhythm curve)"]
        plotPoints["Map Key Plot Points"]
        characterMap["Map Character Appearances"]
    end
    
    novelSetting --> blueprintGen
    chapCount --> blueprintGen
    userGuide --> blueprintGen
    
    blueprintGen --> titleGen
    blueprintGen --> synopsisGen
    blueprintGen --> paceDesign
    blueprintGen --> plotPoints
    blueprintGen --> characterMap
    
    titleGen --> directory["Novel_directory.txt
    (chapter-by-chapter outline)"]
    synopsisGen --> directory
    paceDesign --> directory
    plotPoints --> directory
    characterMap --> directory
```

The blueprint generation is implemented in the `Chapter_blueprint_generate()` function, which creates a detailed chapter-by-chapter outline by:

1. Generating meaningful titles that capture each chapter's essence
2. Creating synopses that outline key events
3. Designing pacing structure with a suspense rhythm curve
4. Mapping plot points across chapters to ensure narrative flow
5. Mapping character appearances to maintain character arcs

This stage produces a `Novel_directory.txt` file containing the complete chapter blueprint.

Sources: [ui/generation_handlers.py:73-113](), [README.md:184-188]()

## Stage 3: Chapter Draft Generation

The third stage involves generating the actual content for each chapter, leveraging both the foundational architecture and contextual information.

**Chapter Draft Generation Flow**
```mermaid
graph TD
    subgraph "Inputs"
        novelSetting["Novel_setting.txt"]
        directory["Novel_directory.txt"]
        prevChapters["Previous Chapter Files"]
        globalSummary["global_summary.txt"]
        charState["character_state.txt"]
        userGuide["User Chapter Guidance"]
        chapNum["Current Chapter Number"]
    end
    
    subgraph "generate_chapter_draft()"
        buildPrompt["build_chapter_prompt()
        (construct context-aware prompt)"]
        
        contextRetrieval["Context Retrieval System"]
        vectorDB[(VectorStore)]
        filter["Knowledge Filter"]
        
        promptReview["Prompt Review (by user)"]
        llmGeneration["LLM Content Generation"]
    end
    
    novelSetting --> buildPrompt
    directory --> buildPrompt
    prevChapters --> contextRetrieval
    globalSummary --> buildPrompt
    charState --> buildPrompt
    userGuide --> buildPrompt
    chapNum --> buildPrompt
    
    contextRetrieval <--> vectorDB
    contextRetrieval --> filter
    filter --> buildPrompt
    
    buildPrompt --> promptReview
    promptReview --> llmGeneration
    
    llmGeneration --> chapterFile["chapter_{num}.txt
    (draft chapter content)"]
```

The chapter generation process is implemented in the `generate_chapter_draft()` function, which creates content by:

1. Building a context-aware prompt using `build_chapter_prompt()`
2. Retrieving relevant context from previous chapters using vector similarity
3. Filtering knowledge to maintain relevance and prevent hallucination
4. Allowing user review/editing of the constructed prompt
5. Generating content using an LLM adapter

This stage produces a draft chapter file (`chapter_X.txt`) for each chapter in the novel.

Sources: [ui/generation_handlers.py:115-300](), [README.md:189-206]()

## Stage 4: Chapter Finalization and Consistency

The final stage finalizes each chapter and ensures consistency with the overall narrative.

**Finalization and Consistency Flow**
```mermaid
graph TD
    subgraph "Inputs"
        chapterDraft["Draft chapter_{num}.txt"]
        novelSetting["Novel_setting.txt"]
        globalSummary["global_summary.txt"]
        charState["character_state.txt"]
    end
    
    subgraph "Finalization Process"
        consistencyCheck{"check_consistency()
        (optional step)"}
        
        editChapter["Edit Chapter Content"]
        
        finalize["finalize_chapter()"]
        
        updateSummary["Update Global Summary"]
        updateCharState["Update Character State"]
        updateVectors["Update Vector Database"]
    end
    
    chapterDraft --> consistencyCheck
    novelSetting --> consistencyCheck
    globalSummary --> consistencyCheck
    charState --> consistencyCheck
    
    consistencyCheck -->|"Issues Found"| editChapter
    editChapter --> finalize
    consistencyCheck -->|"No Issues"| finalize
    
    finalize --> updateSummary
    finalize --> updateCharState
    finalize --> updateVectors
    
    updateSummary --> newSummary["Updated global_summary.txt"]
    updateCharState --> newCharState["Updated character_state.txt"]
    updateVectors --> vectorDB[(VectorStore)]
    
    newSummary --> nextChapter["Next Chapter Generation"]
    newCharState --> nextChapter
    vectorDB --> nextChapter
```

The finalization process involves:

1. Optional consistency checking using `check_consistency()` to detect narrative inconsistencies
2. Finalizing the chapter using `finalize_chapter()`
3. Updating the global summary to reflect the new chapter's events
4. Updating character states to reflect character development
5. Updating the vector database for improved context retrieval in subsequent chapters

This stage maintains narrative coherence throughout the novel generation process.

Sources: [ui/generation_handlers.py:302-384, 386-432](), [README.md:207-211]()

## Data Flow and State Management

The novel generation process creates and maintains several key artifacts that store state across chapters:

**Data Flow Diagram**
```mermaid
graph TD
    subgraph "Generation Functions"
        novelArch["Novel_architecture_generate()"]
        chapterBlueprint["Chapter_blueprint_generate()"]
        chapterGen["generate_chapter_draft()"]
        finalize["finalize_chapter()"]
    end
    
    subgraph "Persistent Artifacts"
        novelSetting["Novel_setting.txt
        (world, characters, plot)"]
        
        directory["Novel_directory.txt
        (chapter outlines)"]
        
        globalSummary["global_summary.txt
        (running narrative summary)"]
        
        charState["character_state.txt
        (character development state)"]
        
        chapterFiles["chapter_{num}.txt files
        (individual chapters)"]
        
        vectorDB[(VectorStore
        (semantic embeddings))]
        
        plotArcs["plot_arcs.txt
        (key plot points and conflicts)"]
    end
    
    novelArch --> novelSetting
    novelSetting --> chapterBlueprint
    chapterBlueprint --> directory
    
    novelSetting --> chapterGen
    directory --> chapterGen
    globalSummary --> chapterGen
    charState --> chapterGen
    vectorDB --> chapterGen
    
    chapterGen --> chapterFiles
    
    chapterFiles --> finalize
    finalize --> globalSummary
    finalize --> charState
    finalize --> vectorDB
    finalize --> plotArcs
```

These artifacts form a connected graph that maintains narrative state across the generation process:

1. **Novel_setting.txt** - Contains foundational worldbuilding, character definitions, and plot structure
2. **Novel_directory.txt** - Contains chapter-by-chapter outlines
3. **global_summary.txt** - Maintains a running summary of all generated chapters
4. **character_state.txt** - Tracks character development, relationships, and states
5. **chapter_X.txt files** - Store the actual chapter content
6. **VectorStore** - Contains semantic embeddings for context retrieval
7. **plot_arcs.txt** - Tracks key plot points and unresolved conflicts

Sources: [README.md:86-101, 172-211]()

## AI Model Integration Architecture

The novel generation process uses an adapter pattern to interface with different LLM and embedding models:

**Model Integration Architecture**
```mermaid
classDiagram
    class NovelGenerator{
        +Novel_architecture_generate()
        +Chapter_blueprint_generate()
        +generate_chapter_draft()
        +finalize_chapter()
    }
    
    class BaseLLMAdapter{
        <<interface>>
        +invoke(prompt: str): str
    }
    
    class BaseEmbeddingAdapter{
        <<interface>>
        +embed_documents(texts: List[str]): List[List[float]]
        +embed_query(query: str): List[float]
    }
    
    class LLMFactory{
        +create_llm_adapter(interface_format, params): BaseLLMAdapter
    }
    
    class EmbeddingFactory{
        +create_embedding_adapter(interface_format, params): BaseEmbeddingAdapter
    }
    
    NovelGenerator --> BaseLLMAdapter: uses
    NovelGenerator --> BaseEmbeddingAdapter: uses
    
    LLMFactory --> BaseLLMAdapter: creates
    EmbeddingFactory --> BaseEmbeddingAdapter: creates
    
    BaseLLMAdapter <|-- OpenAIAdapter
    BaseLLMAdapter <|-- GeminiAdapter
    BaseLLMAdapter <|-- OllamaAdapter
    BaseLLMAdapter <|-- AzureOpenAIAdapter
    
    BaseEmbeddingAdapter <|-- OpenAIEmbeddingAdapter
    BaseEmbeddingAdapter <|-- OllamaEmbeddingAdapter
    BaseEmbeddingAdapter <|-- AzureOpenAIEmbeddingAdapter
```

This adapter architecture enables:

1. Flexible model selection (OpenAI, Gemini, Ollama, etc.)
2. Consistent interface for text generation and embedding creation
3. Extensibility for new model types without changing core logic
4. Configuration-based model selection without code changes

The UI connects to these adapters through configuration parameters in the interface.

Sources: [ui/main_window.py:84-98, 323-332](), [README.md:107-147]()

## Usage Flow from User Perspective

From the user's perspective, the novel generation process follows this workflow:

1. **Configure Parameters**:
   - Set API keys, model names, and other LLM/Embedding parameters
   - Define novel topic, genre, chapter count, and word count
   - Choose file storage location

2. **Generate Novel Architecture**:
   - Click "Step 1. Generate Setting" to create the novel foundation
   - Optionally review and edit the generated `Novel_setting.txt`

3. **Generate Chapter Blueprint**:
   - Click "Step 2. Generate Directory" to create chapter outlines
   - Optionally review and edit the generated `Novel_directory.txt`

4. **Generate Chapters Iteratively**:
   - Set current chapter number
   - Optionally provide chapter-specific guidance
   - Click "Step 3. Generate Chapter Draft"
   - Review and edit the generated chapter
   - Optionally run consistency check
   - Click "Step 4. Finalize Current Chapter"
   - Repeat for each chapter

5. **Complete Novel**:
   - After all chapters are generated, the complete novel exists as individual chapter files

This workflow combines automated generation with user oversight to produce a coherent, high-quality novel.

Sources: [README.md:172-211](), [ui/generation_handlers.py:21-432]()

## Summary

The AI Novel Generator implements a comprehensive, multi-stage process for novel creation that:

1. Builds a solid narrative foundation with world-building, character dynamics, and plot architecture
2. Creates detailed chapter blueprints to guide the generation process
3. Generates chapters with context-aware prompts and semantic retrieval
4. Maintains consistency through state tracking and consistency checking
5. Uses adapter patterns to support multiple AI models

This architecture enables the creation of coherent, character-driven narratives that maintain consistency across long-form fiction.

Sources: [README.md:5-17, 172-211]()

---

# Page: Novel Architecture Generation

# Novel Architecture Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- novel_generator/architecture.py
- prompt_definitions.py

</details>



## Purpose and Scope

This document covers the Novel Architecture Generation system, which is the first major step in the AI novel generation process. It creates the foundational elements of a story - the core concept, characters, world, and plot structure - that serve as the framework for all subsequent chapter generation. For information on how these architectural elements are used to generate individual chapters, see [Chapter Generation](#4.3).

## Overview

The Novel Architecture Generation module follows a structured, step-by-step approach inspired by the "Snowflake Method" of fiction writing. It systematically expands from a single-sentence core idea into a comprehensive novel blueprint through four progressive stages, each building upon the previous.

```mermaid
flowchart TD
    Start([Start]) --> Config["Configuration<br>(Topic, Genre, Chapters)"]
    Config --> CoreSeed["Core Seed Generation<br>(Story Essence)"]
    CoreSeed --> CharDynamics["Character Dynamics<br>(Character Creation)"]
    CharDynamics --> CharState["Character State Initialization<br>(Tracking System)"]
    CharDynamics --> WorldBuild["World Building<br>(Setting & Rules)"]
    WorldBuild --> PlotArch["Plot Architecture<br>(Three-Act Structure)"]
    PlotArch --> Output["Novel Architecture<br>Output"]
    Output --> NextStage([To Chapter Blueprint Generation])
    
    style Start fill:#f9f9f9,stroke:#333
    style NextStage fill:#f9f9f9,stroke:#333
```

Sources: [novel_generator/architecture.py:48-202]()

## Architecture Generation Process

The architecture generation process is implemented in the `Novel_architecture_generate()` function, which orchestrates the sequential creation of each component through carefully crafted prompts to language models.

### Process Flow

```mermaid
sequenceDiagram
    participant Controller as "Novel_architecture_generate()"
    participant LLM as "LLM Adapter"
    participant Storage as "File Storage"
    
    Controller->>Storage: Check for partial_architecture.json
    Storage-->>Controller: Return any saved progress
    
    rect rgb(240,240,240)
    note right of Controller: Step 1: Core Seed
    Controller->>LLM: core_seed_prompt
    LLM-->>Controller: core_seed_result
    Controller->>Storage: Save partial progress
    end
    
    rect rgb(240,240,240)
    note right of Controller: Step 2: Character Dynamics
    Controller->>LLM: character_dynamics_prompt
    LLM-->>Controller: character_dynamics_result
    Controller->>Storage: Save partial progress
    
    Controller->>LLM: create_character_state_prompt
    LLM-->>Controller: character_state_init
    Controller->>Storage: Save character_state.txt
    end
    
    rect rgb(240,240,240)
    note right of Controller: Step 3: World Building
    Controller->>LLM: world_building_prompt
    LLM-->>Controller: world_building_result
    Controller->>Storage: Save partial progress
    end
    
    rect rgb(240,240,240)
    note right of Controller: Step 4: Plot Architecture
    Controller->>LLM: plot_architecture_prompt
    LLM-->>Controller: plot_arch_result
    Controller->>Storage: Save partial progress
    end
    
    Controller->>Storage: Combine results into Novel_architecture.txt
    Controller->>Storage: Remove partial_architecture.json
```

Sources: [novel_generator/architecture.py:48-202](), [prompt_definitions.py:160-264]()

### Key Components and Their Relationships

```mermaid
graph LR
    subgraph "Core Seed"
        CoreSeed["Single-Sentence<br>Story Premise"]
    end
    
    subgraph "Character System"
        Characters["3-6 Characters"]
        Dynamics["Relationship<br>Network"]
        CharState["Character<br>State Tracker"]
    end
    
    subgraph "World Building"
        Physical["Physical<br>Dimension"]
        Social["Social<br>Dimension"]
        Metaphorical["Metaphorical<br>Dimension"]
    end
    
    subgraph "Plot Structure"
        Act1["Act I<br>(Setup)"]
        Act2["Act II<br>(Confrontation)"]
        Act3["Act III<br>(Resolution)"]
    end
    
    CoreSeed --> Characters
    CoreSeed --> World
    Characters --> Dynamics
    Characters --> CharState
    Characters --> Plot
    World --> Plot
    Physical --> World
    Social --> World
    Metaphorical --> World
    Plot --> Act1
    Plot --> Act2
    Plot --> Act3
```

Sources: [prompt_definitions.py:160-264]()

## Generation Components

### 1. Core Seed Generation

The Core Seed is a single-sentence formula that encapsulates the essence of the story. It follows a specific pattern that includes the main character, central conflict, key action, potential consequences, and hint at deeper complications.

**Input Parameters:**
- Topic
- Genre
- Number of chapters
- Words per chapter

**Output:**
A concise 25-100 word statement following the pattern:
> "When [protagonist] confronts [core event], they must [key action], or else [dire consequence]; meanwhile, [hidden larger crisis] is developing."

**Implementation:**
```
core_seed_prompt = """
作为专业作家，请用"雪花写作法"第一步构建故事核心：
主题：{topic}
类型：{genre}
篇幅：约{number_of_chapters}章（每章{word_number}字）

请用单句公式概括故事本质，例如：
"当[主角]遭遇[核心事件]，必须[关键行动]，否则[灾难后果]；与此同时，[隐藏的更大危机]正在发酵。"

要求：
1. 必须包含显性冲突与潜在危机
2. 体现人物核心驱动力
3. 暗示世界观关键矛盾
4. 使用25-100字精准表达

仅返回故事核心文本，不要解释任何内容。
"""
```

Sources: [prompt_definitions.py:160-177](), [novel_generator/architecture.py:88-107]()

### 2. Character Dynamics Generation

The Character Dynamics component designs 3-6 core characters with detailed attributes, motivations, and interconnected relationships that drive story conflicts.

**Input:**
- Core Seed
- User guidance

**Output:**
For each character:
- Background, appearance, gender, age, occupation
- Hidden secrets or potential weaknesses
- Core motivation triangle (surface pursuit, emotional desire, spiritual need)
- Character arc design (initial state, trigger event, cognitive dissonance, transformation point, final state)
- Relationship conflict network with other characters

**Implementation:**
```
character_dynamics_prompt = """
基于以下元素：
- 内容指导：{user_guidance}
- 核心种子：{core_seed}

请设计3-6个具有动态变化潜力的核心角色，每个角色需包含：
特征：
- 背景、外貌、性别、年龄、职业等
- 暗藏的秘密或潜在弱点(可与世界观或其他角色有关)

核心驱动力三角：
- 表面追求（物质目标）
- 深层渴望（情感需求）
- 灵魂需求（哲学层面）

角色弧线设计：
初始状态 → 触发事件 → 认知失调 → 蜕变节点 → 最终状态

关系冲突网：
- 与其他角色的关系或对立点
- 与至少两个其他角色的价值观冲突
- 一个合作纽带
- 一个隐藏的背叛可能性

要求：
仅给出最终文本，不要解释任何内容。
"""
```

Sources: [prompt_definitions.py:179-206](), [novel_generator/architecture.py:107-123]()

### 3. Character State Initialization

After creating character dynamics, the system initializes a character state tracking document that will be updated as chapters are generated.

**Input:**
- Character dynamics

**Output:**
A structured document tracking for each character:
- Items/possessions
- Abilities/skills
- Physical and psychological state
- Relationship network
- Key events affecting the character

**Implementation:**
```
create_character_state_prompt = """
依据当前角色动力学设定：{character_dynamics}

请生成一个角色状态文档，内容格式：
例：
张三：
├──物品:
│  ├──青衫：一件破损的青色长袍，带有暗红色的污渍
│  └──寒铁长剑：一柄断裂的铁剑，剑身上刻有古老的符文
├──能力
│  ├──技能1：强大的精神感知能力：能够察觉到周围人的心中活动
│  └──技能2：无形攻击：能够释放一种无法被视觉捕捉的精神攻击
├──状态
│  ├──身体状态: 身材挺拔，穿着华丽的铠甲，面色冷峻
│  └──心理状态: 目前的心态比较平静，但内心隐藏着对柳溪镇未来掌控的野心和不安
├──主要角色间关系网
│  ├──李四：张三从小就与她有关联，对她的成长一直保持关注
│  └──王二：两人之间有着复杂的过去，最近因一场冲突而让对方感到威胁
├──触发或加深的事件
│  ├──村庄内突然出现不明符号：这个不明符号似乎在暗示柳溪镇即将发生重大事件
│  └──李四被刺穿皮肤：这次事件让两人意识到对方的强大实力，促使他们迅速离开队伍
"""
```

Sources: [prompt_definitions.py:379-428](), [novel_generator/architecture.py:123-140]()

### 4. World Building Generation

The World Building component creates a three-dimensional setting with interlinked physical, social, and metaphorical aspects.

**Input:**
- Core Seed
- User guidance

**Output:**
A comprehensive world matrix with three dimensions:
1. Physical dimension (spatial structure, timeline, rule systems)
2. Social dimension (power structures, cultural taboos, economic resources)
3. Metaphorical dimension (visual symbols, climate/environment as psychological mirrors, architectural symbolism)

**Implementation:**
```
world_building_prompt = """
基于以下元素：
- 内容指导：{user_guidance}
- 核心冲突："{core_seed}"

为服务上述内容，请构建三维交织的世界观：

1. 物理维度：
- 空间结构（地理×社会阶层分布图）
- 时间轴（关键历史事件年表）
- 法则体系（物理/魔法/社会规则的漏洞点）

2. 社会维度：
- 权力结构断层线（可引发冲突的阶层/种族/组织矛盾）
- 文化禁忌（可被打破的禁忌及其后果）
- 经济命脉（资源争夺焦点）

3. 隐喻维度：
- 贯穿全书的视觉符号系统（如反复出现的意象）
- 氣候/环境变化映射的心理状态
- 建筑风格暗示的文明困境

要求：
每个维度至少包含3个可与角色决策产生互动的动态元素。
仅给出最终文本，不要解释任何内容。
"""
```

Sources: [prompt_definitions.py:208-234](), [novel_generator/architecture.py:140-156]()

### 5. Plot Architecture Generation

The Plot Architecture component establishes a three-act structure with specific plot points, turning moments, and narrative progression.

**Input:**
- Core Seed
- Character dynamics
- World building
- User guidance

**Output:**
A three-act structure with specified elements for each act:
1. Act I (Setup): Normal state anomalies, story lines introduction, catalytic event, protagonist's incorrect response
2. Act II (Confrontation): Plot escalation, dual pressures, false victory, darkest moment
3. Act III (Resolution): Cost revelation, nested plot twists, resolution, open questions

**Implementation:**
```
plot_architecture_prompt = """
基于以下元素：
- 内容指导：{user_guidance}
- 核心种子：{core_seed}
- 角色体系：{character_dynamics}
- 世界观：{world_building}

要求按以下结构设计：
第一幕（触发） 
- 日常状态中的异常征兆（3处铺垫）
- 引出故事：展示主线、暗线、副线的开端
- 关键事件：打破平衡的催化剂（需改变至少3个角色的关系）
- 错误抉择：主角的认知局限导致的错误反应

第二幕（对抗）
- 剧情升级：主线+副线的交叉点
- 双重压力：外部障碍升级+内部挫折
- 虚假胜利：看似解决实则深化危机的转折点
- 灵魂黑夜：世界观认知颠覆时刻

第三幕（解决）
- 代价显现：解决危机必须牺牲的核心价值
- 嵌套转折：至少包含三层认知颠覆（表面解→新危机→终极抉择）
- 余波：留下2个开放式悬念因子

每个阶段需包含3个关键转折点及其对应的伏笔回收方案。
仅给出最终文本，不要解释任何内容。
"""
```

Sources: [prompt_definitions.py:236-264](), [novel_generator/architecture.py:156-173]()

## Data Model and File Structure

The Novel Architecture Generation process produces several key files that are used throughout the novel generation process:

| File | Description | Usage |
|------|-------------|-------|
| `Novel_architecture.txt` | Combined output of all architecture components | Consulted during chapter generation for consistency and continuity |
| `character_state.txt` | Detailed tracking of character attributes, relationships and events | Updated after each chapter to maintain narrative consistency |
| `partial_architecture.json` | Temporary storage of generation progress | Enables resumption if process is interrupted |

```mermaid
graph LR
    subgraph "Inputs"
        UserParams["User Parameters<br>(topic, genre, chapters)"]
        UserGuidance["User Guidance<br>(optional directives)"]
    end
    
    subgraph "Process Files"
        PartialArch["partial_architecture.json<br>(progress tracking)"]
    end
    
    subgraph "Output Files"
        NovelArch["Novel_architecture.txt<br>(comprehensive blueprint)"]
        CharState["character_state.txt<br>(character tracker)"]
    end
    
    subgraph "Next Phase"
        ChapterBlueprint["Chapter Blueprint<br>Generation"]
    end
    
    UserParams --> Novel_architecture_generate
    UserGuidance --> Novel_architecture_generate
    Novel_architecture_generate --> PartialArch
    PartialArch --> Novel_architecture_generate
    Novel_architecture_generate --> NovelArch
    Novel_architecture_generate --> CharState
    NovelArch --> ChapterBlueprint
    CharState --> ChapterBlueprint
```

Sources: [novel_generator/architecture.py:21-47](), [novel_generator/architecture.py:173-202]()

## Error Handling and Recovery

The architecture generation system includes robust error handling to manage potential failures during the LLM invocation process:

1. **Partial Progress Saving**: After each successful step, results are saved to `partial_architecture.json`
2. **Progress Resume**: If the generation process is interrupted, it automatically resumes from the last successful step
3. **Empty Response Detection**: The system checks for empty or invalid responses from the LLM and logs warnings
4. **Clean Completion**: Once all steps are successfully completed, the temporary tracking file is removed

```mermaid
flowchart TD
    Start([Start]) --> LoadPartial["Load partial_architecture.json<br>(if exists)"]
    LoadPartial --> CheckCore{"Core seed<br>exists?"}
    CheckCore -->|No| GenCore["Generate<br>core seed"]
    GenCore --> CoreSuccess{"Success?"}
    CoreSuccess -->|No| SavePartial["Save partial<br>progress"]
    SavePartial --> End([End])
    CoreSuccess -->|Yes| SaveCore["Save core seed<br>to partial_architecture.json"]
    
    CheckCore -->|Yes| CheckChar{"Character<br>dynamics exists?"}
    SaveCore --> CheckChar
    
    CheckChar -->|No| GenChar["Generate<br>character dynamics"]
    GenChar --> CharSuccess{"Success?"}
    CharSuccess -->|No| SavePartial
    CharSuccess -->|Yes| SaveChar["Save character dynamics<br>to partial_architecture.json"]
    
    CheckChar -->|Yes| CheckCharState{"Character state<br>exists?"}
    SaveChar --> CheckCharState
    
    CheckCharState -->|No| GenCharState["Generate<br>character state"]
    GenCharState --> CharStateSuccess{"Success?"}
    CharStateSuccess -->|No| SavePartial
    CharStateSuccess -->|Yes| SaveCharState["Save character state<br>to files"]
    
    CheckCharState -->|Yes| CheckWorld{"World building<br>exists?"}
    SaveCharState --> CheckWorld
    
    CheckWorld -->|No| GenWorld["Generate<br>world building"]
    GenWorld --> WorldSuccess{"Success?"}
    WorldSuccess -->|No| SavePartial
    WorldSuccess -->|Yes| SaveWorld["Save world building<br>to partial_architecture.json"]
    
    CheckWorld -->|Yes| CheckPlot{"Plot architecture<br>exists?"}
    SaveWorld --> CheckPlot
    
    CheckPlot -->|No| GenPlot["Generate<br>plot architecture"]
    GenPlot --> PlotSuccess{"Success?"}
    PlotSuccess -->|No| SavePartial
    PlotSuccess -->|Yes| SavePlot["Save plot architecture<br>to partial_architecture.json"]
    
    CheckPlot -->|Yes| CombineResults["Combine all results into<br>Novel_architecture.txt"]
    SavePlot --> CombineResults
    CombineResults --> RemovePartial["Remove<br>partial_architecture.json"]
    RemovePartial --> End
```

Sources: [novel_generator/architecture.py:21-47](), [novel_generator/architecture.py:88-202]()

## Integration with Other System Components

The Novel Architecture Generation is the first major step in the novel creation pipeline, directly feeding into subsequent processes:

```mermaid
graph TD
    subgraph "Novel Architecture Generation"
        ArchGen["Novel_architecture_generate()"]
        CoreSeed["Core Seed"]
        CharDyn["Character Dynamics"]
        WorldBuild["World Building"]
        PlotArch["Plot Architecture"]
        CharState["Character State"]
        
        ArchGen --> CoreSeed
        ArchGen --> CharDyn
        ArchGen --> WorldBuild
        ArchGen --> PlotArch
        CharDyn --> CharState
    end
    
    subgraph "Chapter Blueprint Generation"
        BlueprintGen["chapter_blueprint_generate()"]
        ChapterList["Chapter List"]
    end
    
    subgraph "Chapter Generation"
        ChapterGen["generate_chapter()"]
        Chapter["Chapter Content"]
        UpdatedCharState["Updated Character State"]
        GlobalSummary["Global Summary"]
    end
    
    CoreSeed --> BlueprintGen
    CharDyn --> BlueprintGen
    WorldBuild --> BlueprintGen
    PlotArch --> BlueprintGen
    
    ChapterList --> ChapterGen
    CharState --> ChapterGen
    ChapterGen --> Chapter
    ChapterGen --> UpdatedCharState
    ChapterGen --> GlobalSummary
    
    UpdatedCharState -.-> CharState
```

Sources: [novel_generator/architecture.py:48-76]()

## Prompt System Design

The architecture generation process relies on carefully crafted prompts that implement specific writing methodologies. The key patterns in these prompts include:

1. **Structured Input Integration**: Each prompt builds upon previous outputs
2. **Explicit Format Requirements**: Clear output structure definitions
3. **Methodology-Based Design**: Incorporation of established writing techniques (Snowflake Method, Three-Act Structure)
4. **Dynamic Element Requirements**: Specification of interaction points between components
5. **Constraint Definition**: Clear boundaries for each component's scope

```mermaid
graph TD
    subgraph "Input Parameters"
        Topic["Topic"]
        Genre["Genre"]
        Chapters["Chapter Count"]
        WordCount["Words per Chapter"]
        UserGuidance["User Guidance"]
    end
    
    subgraph "Prompt Templates"
        CoreSeedPrompt["core_seed_prompt"]
        CharDynPrompt["character_dynamics_prompt"]
        CharStatePrompt["create_character_state_prompt"]
        WorldPrompt["world_building_prompt"]
        PlotPrompt["plot_architecture_prompt"]
    end
    
    subgraph "Generated Content"
        CoreSeed["Core Seed"]
        CharDyn["Character Dynamics"]
        CharState["Character State"]
        World["World Building"]
        Plot["Plot Architecture"]
    end
    
    Topic --> CoreSeedPrompt
    Genre --> CoreSeedPrompt
    Chapters --> CoreSeedPrompt
    WordCount --> CoreSeedPrompt
    CoreSeedPrompt --> CoreSeed
    
    CoreSeed --> CharDynPrompt
    UserGuidance --> CharDynPrompt
    CharDynPrompt --> CharDyn
    
    CharDyn --> CharStatePrompt
    CharStatePrompt --> CharState
    
    CoreSeed --> WorldPrompt
    UserGuidance --> WorldPrompt
    WorldPrompt --> World
    
    CoreSeed --> PlotPrompt
    CharDyn --> PlotPrompt
    World --> PlotPrompt
    UserGuidance --> PlotPrompt
    PlotPrompt --> Plot
```

Sources: [prompt_definitions.py:160-428]()

## Technical Implementation

The architecture generation functionality is implemented in the `Novel_architecture_generate()` function, which coordinates the process of creating each architectural component and managing the resulting data.

### Function Signature

```python
def Novel_architecture_generate(
    interface_format: str,
    api_key: str,
    base_url: str,
    llm_model: str,
    topic: str,
    genre: str,
    number_of_chapters: int,
    word_number: int,
    filepath: str,
    user_guidance: str = "",
    temperature: float = 0.7,
    max_tokens: int = 2048,
    timeout: int = 600
) -> None
```

Key parameters:
- `interface_format`: The LLM provider interface to use
- `topic`, `genre`: Story parameters
- `number_of_chapters`, `word_number`: Story size
- `user_guidance`: Optional additional instructions
- `filepath`: Where to store output files

Sources: [novel_generator/architecture.py:48-62]()

---

# Page: Chapter Blueprint Generation

# Chapter Blueprint Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- chapter_directory_parser.py
- novel_generator/blueprint.py
- prompt_definitions.py

</details>



## Purpose and Scope

The Chapter Blueprint Generation subsystem is responsible for creating a detailed outline of all chapters in the novel. These outlines serve as the structural framework that guides the actual chapter content generation process. The blueprint defines key narrative elements including chapter roles, suspense dynamics, foreshadowing opportunities, and plot twists for each chapter.

This document explains how chapter blueprints are created and structured. For information about the initial novel architecture generation that precedes this step, see [Novel Architecture Generation](#4.1). For details about how these blueprints are used in actual chapter creation, see [Chapter Generation](#4.3).

Sources: [prompt_definitions.py:266-358](), [novel_generator/blueprint.py:1-9]()

## Overview of the Blueprint Generation Process

The Chapter Blueprint Generation process transforms the high-level novel architecture into a detailed chapter-by-chapter outline. This process ensures narrative coherence, proper pacing, and strategic distribution of tension throughout the novel.

```mermaid
flowchart TD
    subgraph "Inputs"
        ArchitectureFile["Novel_architecture.txt"]
        UserGuidance["User Guidance"]
        ChapterCount["Number of Chapters"]
    end

    subgraph "Processing"
        CheckExisting["Check for Existing Blueprint"]
        ComputeChunkSize["Compute Chunk Size"]
        
        subgraph "Generation Strategies"
            SingleShot["Single-Shot Generation"]
            ChunkedGeneration["Chunked Generation"]
            ResumeGeneration["Resume Generation"]
        end
        
        FormatPrompt["Format Appropriate Prompt"]
        InvokeLLM["Invoke LLM Adapter"]
    end

    subgraph "Output"
        BlueprintFile["Novel_directory.txt"]
    end

    ArchitectureFile --> CheckExisting
    UserGuidance --> FormatPrompt
    ChapterCount --> ComputeChunkSize
    
    CheckExisting -->|"Exists"| ResumeGeneration
    CheckExisting -->|"Does Not Exist"| ComputeChunkSize
    
    ComputeChunkSize -->|"Chunks ≥ Chapters"| SingleShot
    ComputeChunkSize -->|"Chunks < Chapters"| ChunkedGeneration
    
    SingleShot --> FormatPrompt
    ChunkedGeneration --> FormatPrompt
    ResumeGeneration --> FormatPrompt
    
    FormatPrompt --> InvokeLLM
    InvokeLLM --> BlueprintFile
```

Sources: [novel_generator/blueprint.py:44-173]()

## Blueprint Format and Structure

Each chapter in the blueprint follows a consistent structure that defines key narrative elements. This structured format enables systematic processing by downstream components like the Chapter Generator.

```mermaid
classDiagram
    class ChapterBlueprint {
        chapter_number: int
        chapter_title: string
        chapter_role: string
        chapter_purpose: string
        suspense_level: string
        foreshadowing: string
        plot_twist_level: string
        chapter_summary: string
    }

    class ChapterBlueprintExample {
        chapter_number: 5
        chapter_title: "暗影中的密谋"
        chapter_role: "关键转折点"
        chapter_purpose: "揭示反派真实动机"
        suspense_level: "紧凑递进"
        foreshadowing: "埋设(身份线索)→强化(势力冲突)"
        plot_twist_level: "★★★☆☆"
        chapter_summary: "主角发现反派背后隐藏的更大阴谋"
    }

    ChapterBlueprint <|-- ChapterBlueprintExample
```

Each blueprint component serves a specific narrative purpose:

| Component | Purpose | Example |
|-----------|---------|---------|
| chapter_number | Sequential identifier | 5 |
| chapter_title | Thematic summary of chapter | "暗影中的密谋" |
| chapter_role | Chapter's function in narrative | "关键转折点" |
| chapter_purpose | Specific narrative goal | "揭示反派真实动机" |
| suspense_level | Tension/pacing descriptor | "紧凑递进" |
| foreshadowing | Narrative setup elements | "埋设(身份线索)→强化(势力冲突)" |
| plot_twist_level | Surprise factor rating | "★★★☆☆" |
| chapter_summary | Concise plot description | "主角发现反派背后隐藏的更大阴谋" |

Sources: [chapter_directory_parser.py:5-17](), [prompt_definitions.py:285-302]()

## Implementation Details

### Chunked Generation Strategy

For novels with many chapters, the system uses a chunked generation approach to handle token limitations of LLMs.

```mermaid
flowchart TB
    Start([Start]) --> ComputeChunkSize["compute_chunk_size()"]
    ComputeChunkSize --> CheckExisting{"Existing\nBlueprint?"}
    
    CheckExisting -->|"Yes"| ParseExisting["Parse existing chapters"]
    CheckExisting -->|"No"| InitializeNew["Initialize empty blueprint"]
    
    ParseExisting --> FindStart["Find starting chapter number"]
    InitializeNew --> SetStartToOne["Set starting chapter to 1"]
    
    FindStart --> ChunkLoop["Start chunk generation loop"]
    SetStartToOne --> ChunkLoop
    
    ChunkLoop --> DefineRange["Define chunk range (current_start to current_end)"]
    DefineRange --> LimitContent["limit_chapter_blueprint() - Keep only recent 100 chapters"]
    LimitContent --> FormatPrompt["Format chunked blueprint prompt"]
    FormatPrompt --> InvokeLLM["Invoke LLM adapter"]
    InvokeLLM --> AppendResult["Append result to blueprint"]
    AppendResult --> SaveFile["Save to Novel_directory.txt"]
    
    SaveFile --> CheckComplete{"All chapters\ngenerated?"}
    CheckComplete -->|"No"| UpdateStart["Advance to next chunk"]
    CheckComplete -->|"Yes"| Complete([Complete])
    
    UpdateStart --> ChunkLoop
```

Sources: [novel_generator/blueprint.py:14-43](), [novel_generator/blueprint.py:90-173]()

### Key Functions

The blueprint generation system relies on several key functions:

1. **`compute_chunk_size()`**: Calculates how many chapters to generate in each chunk based on token limits
   ```python
   # Estimated formula:
   chunk_size = (floor(max_tokens/100/10)*10) - 10
   ```

2. **`limit_chapter_blueprint()`**: Trims the existing blueprint to only include the most recent chapters (to avoid token limits)

3. **`Chapter_blueprint_generate()`**: Main function that orchestrates the blueprint generation process

4. **`parse_chapter_blueprint()`**: Parser that extracts structured data from the text-based blueprint

Sources: [novel_generator/blueprint.py:14-29](), [novel_generator/blueprint.py:31-42](), [chapter_directory_parser.py:5-110]()

## Prompt Engineering for Blueprint Generation

The system uses two specialized prompts for chapter blueprint generation:

1. **Full Blueprint Prompt** (`chapter_blueprint_prompt`): Used for single-shot generation when all chapters can be generated at once

2. **Chunked Blueprint Prompt** (`chunked_chapter_blueprint_prompt`): Used when generating chapters in chunks, which includes context about previously generated chapters

Both prompts follow the "Snowflake Method" approach to novel structuring, with specific emphasis on narrative rhythm and suspense curves.

The prompts instruct the LLM to:
- Create chapter clusters of 3-5 chapters that form cohesive suspense units
- Design a "cognitive roller coaster" with 2 tense chapters followed by 1 buffer chapter
- Define specific narrative elements for each chapter (role, purpose, suspense level, etc.)
- Maintain narrative coherence across chapter boundaries

Sources: [prompt_definitions.py:266-309](), [prompt_definitions.py:310-358]()

## Integration with Novel Generation Pipeline

The Chapter Blueprint Generation component sits between the Novel Architecture Generation and Chapter Generation components in the overall pipeline.

```mermaid
flowchart LR
    subgraph "4.1" 
        NovelArch["Novel Architecture\nGeneration"]
    end
    
    subgraph "4.2"
        BlueprintGen["Chapter Blueprint\nGeneration"]
    end
    
    subgraph "4.3"
        ChapterGen["Chapter\nGeneration"]
    end
    
    NovelArch -->|"Novel_architecture.txt"| BlueprintGen
    BlueprintGen -->|"Novel_directory.txt"| ChapterGen
    
    subgraph "File System"
        ArchFile["Novel_architecture.txt"]
        DirFile["Novel_directory.txt"]
        ChapterFiles["Chapter_*.txt files"]
    end
    
    NovelArch --> ArchFile
    ArchFile --> BlueprintGen
    BlueprintGen --> DirFile
    DirFile --> ChapterGen
    ChapterGen --> ChapterFiles
```

Sources: [novel_generator/blueprint.py:65-73](), [novel_generator/blueprint.py:135-142]()

## Processing Blueprint Data for Chapter Generation

The blueprint data is parsed by the `chapter_directory_parser.py` module, which converts the text-based blueprint into structured data that can be consumed by the Chapter Generation process.

```mermaid
flowchart TD
    BlueprintTxt["Novel_directory.txt\n(Text Format)"] --> Parser["parse_chapter_blueprint()"]
    Parser --> StructuredData["Structured Chapter Data\n(List of Dictionaries)"]
    
    StructuredData --> ChapterGen["Chapter Generation Process"]
    
    BlueprintTxt --> SingleChapterParser["get_chapter_info_from_blueprint()"]
    SingleChapterParser -->|"For specific chapter"| SingleChapterData["Single Chapter Blueprint\n(Dictionary)"]
    
    SingleChapterData --> ChapterTemplate["Chapter Template Generation"]
    ChapterTemplate --> ChapterDraft["Chapter Draft"]
```

Sources: [chapter_directory_parser.py:5-132]()

## Error Handling and Robustness

The blueprint generation component includes several robustness features:

1. **Resumption Capability**: Can detect and continue from partially generated blueprints
2. **Chunk Size Adaptation**: Adjusts chunks based on token limitations
3. **Context Limitation**: Trims context to avoid token overflows
4. **Error Detection**: Validates output and handles empty generation results

These features ensure the system can reliably generate blueprints for novels of varying sizes and complexity.

Sources: [novel_generator/blueprint.py:90-126](), [novel_generator/blueprint.py:159-173]()

---

# Page: Chapter Generation

# Chapter Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- novel_generator/chapter.py
- prompt_definitions.py
- ui/generation_handlers.py
- ui/main_window.py

</details>



This document describes the chapter generation subsystem of the AI Novel Generator, which transforms chapter blueprints and novel architectures into fully written chapter content. This component sits between [Chapter Blueprint Generation](#4.2) and [Chapter Finalization and Consistency](#4.4) in the overall novel creation pipeline.

## Overview

The chapter generation system creates draft chapters by integrating multiple information sources:
- Novel architecture and world-building details
- Chapter blueprint specifications 
- Previous chapter content and summaries
- Character state information
- Relevant knowledge from vector database
- User guidance and preferences

The system uses a sophisticated prompt construction mechanism to guide the LLM in generating cohesive, contextually-aware, and narratively consistent chapter content.

Sources: [novel_generator/chapter.py:513-586](), [ui/generation_handlers.py:115-300]()

## Architecture

The chapter generation subsystem follows a multi-stage architecture that separates the concerns of context gathering, prompt construction, and text generation.

### Chapter Generation Component Architecture

```mermaid
flowchart TD
    subgraph "UI Layer"
        GCDU["generate_chapter_draft_ui()"]
        PDR["Prompt Dialog & Review"]
    end

    subgraph "Service Layer"
        BCP["build_chapter_prompt()"]
        GCD["generate_chapter_draft()"]
        SRC["summarize_recent_chapters()"]
    end

    subgraph "Knowledge Integration"
        GRC["get_relevant_context_from_vector_store()"]
        GFK["get_filtered_knowledge_context()"]
        GSK["knowledge_search_prompt"]
    end

    subgraph "Context Sources"
        NA["Novel Architecture"]
        BP["Chapter Blueprint"]
        GS["Global Summary"]
        CS["Character State"]
        PC["Previous Chapters"]
        UG["User Guidance"]
    end

    subgraph "AI Services"
        LLM["LLM Adapter"]
        EMB["Embedding Adapter"]
    end

    subgraph "Storage"
        VS["Vector Store"]
        FS["File Storage"]
    end

    %% UI to Service
    GCDU --> PDR
    PDR --> GCD

    %% Service Layer Flow
    GCDU --> BCP
    BCP --> SRC
    BCP --> GSK
    GSK --> GRC
    GRC --> GFK
    BCP --> GCD
    GCD --> LLM

    %% Context Sources
    NA --> BCP
    BP --> BCP
    GS --> BCP
    CS --> BCP
    PC --> BCP
    PC --> SRC
    UG --> BCP

    %% Storage Integration
    GRC --> VS
    EMB --> VS
    LLM --> FS
    GCD --> FS
```

Sources: [novel_generator/chapter.py:513-586](), [novel_generator/chapter.py:272-511]()

## Workflow

The chapter generation process follows a detailed workflow that handles different scenarios for first chapters versus subsequent chapters, integrates knowledge appropriately, and enables user review of prompts before final generation.

### Chapter Generation Process Flow

```mermaid
sequenceDiagram
    participant UI as UI (generation_handlers.py)
    participant Builder as ChapterPromptBuilder
    participant Knowledge as KnowledgeProcessor
    participant Generator as ChapterGenerator
    participant Storage as FileStorage
    participant LLM as LLM Adapter
    participant Vector as Vector Store

    UI->>Builder: build_chapter_prompt()
    
    alt First Chapter
        Builder->>Storage: Get novel architecture
        Storage-->>Builder: Novel architecture text
        Builder->>Generator: Use first_chapter_draft_prompt
    else Subsequent Chapter
        Builder->>Storage: Get previous chapters
        Storage-->>Builder: Recent chapter texts
        Builder->>Builder: summarize_recent_chapters()
        Builder->>Storage: Get global summary, character state
        Storage-->>Builder: Global summary, character state
        
        Builder->>Knowledge: Generate search keywords
        Knowledge->>LLM: Invoke with knowledge_search_prompt
        LLM-->>Knowledge: Search keywords
        
        Knowledge->>Vector: Query with keywords
        Vector-->>Knowledge: Retrieved contexts
        
        Knowledge->>LLM: Filter with knowledge_filter_prompt
        LLM-->>Knowledge: Filtered knowledge
        Knowledge-->>Builder: Integrated knowledge

        Builder->>Generator: Use next_chapter_draft_prompt
    end
    
    Builder-->>UI: Complete prompt text
    UI->>UI: Display prompt for review
    UI->>Generator: generate_chapter_draft()
    Generator->>LLM: Invoke LLM with prompt
    LLM-->>Generator: Generated chapter text
    Generator->>Storage: Save draft chapter
    Generator-->>UI: Return chapter content
    UI->>UI: Display chapter content
```

Sources: [ui/generation_handlers.py:115-300](), [novel_generator/chapter.py:272-511](), [novel_generator/chapter.py:513-586]()

## Prompt Construction

The core of the chapter generation system is the sophisticated prompt construction mechanism implemented in `build_chapter_prompt()`. This function dynamically builds a comprehensive prompt that guides the LLM in generating a coherent and context-aware chapter.

### Key Components of Chapter Prompts

1. **Chapter Metadata**: Information from the chapter blueprint including title, purpose, suspense level, and other narrative elements
2. **Context Integration**: Previous chapter content, global story summary, and character states
3. **Knowledge Elements**: Relevant information retrieved from vector database
4. **Structure Guidance**: Narrative structure direction including scene construction guidelines
5. **Creativity Parameters**: Balance between adherence to blueprint and creative writing

### Prompt Type Selection

The system uses different prompt templates based on the chapter number:

- For the first chapter: `first_chapter_draft_prompt` focusing on world introduction and initial setting
- For subsequent chapters: `next_chapter_draft_prompt` emphasizing continuity and narrative development

### Prompt Example Structure

For subsequent chapters, the prompt includes:
- Previous context (global summary, previous chapter ending)
- Current chapter metadata (title, role, purpose, etc.)
- Next chapter information (for continuity planning)
- Knowledge resources (filtered from vector store)
- User guidance
- Content generation rules and constraints

Sources: [prompt_definitions.py:492-538](), [prompt_definitions.py:540-624](), [novel_generator/chapter.py:272-511]()

## Knowledge Integration

A key feature of the chapter generation system is its ability to integrate relevant knowledge from previous chapters and external sources to maintain narrative consistency and enrich the chapter content.

### Knowledge Retrieval and Filtering Process

```mermaid
flowchart TD
    subgraph "Knowledge Query Generation"
        CP["Chapter Parameters"] --> SP["knowledge_search_prompt"]
        SP --> QG["LLM Generates Queries"]
        QG --> KW["Keyword Groups"]
    end

    subgraph "Vector Store Querying"
        KW --> VS["Vector Store Query"]
        VS --> RC["Raw Contexts"]
        EA["Embedding Adapter"] --> VS
        VS --> VC["Vector Collection"]
    end

    subgraph "Knowledge Processing"
        RC --> CR["Content Rules Application"]
        CR --> PT["Processed Texts"]
        PT --> KF["knowledge_filter_prompt"]
        KF --> FC["Filtered Content"]
    end

    subgraph "Prompt Integration"
        FC --> PI["Integrate into Prompt"]
        PI --> FP["Final Prompt"]
    end
```

### Knowledge Processing Rules

The system applies several rules to process retrieved knowledge:

| Rule Type | Description | Implementation |
|-----------|-------------|----------------|
| Time Distance Rule | Handles content based on how recent it appeared in the story | Skips very recent content, requires modification for moderately recent content |
| Content Type Rule | Different handling for technical knowledge vs. narrative elements | Prioritizes technical writing techniques and worldbuilding over plot elements |
| Similarity Control | Prevents excessive repetition of content | Requires different levels of rewriting based on similarity percentage |
| Conflict Detection | Identifies and handles potential narrative conflicts | Marks conflicts for author attention |

Sources: [novel_generator/chapter.py:165-213](), [novel_generator/chapter.py:215-270]()

## User Interface Integration

The chapter generation system provides a robust user interface that allows authors to review and edit the constructed prompt before generating the chapter.

### Dialog-Based Review Process

Before final generation, the system:
1. Constructs the initial prompt
2. Presents it to the user in an editable dialog
3. Allows the user to modify prompt parameters
4. Provides options to confirm or cancel generation
5. Uses the edited prompt for final generation

This approach balances the automation benefits of AI with human creative control.

Sources: [ui/generation_handlers.py:174-261]()

## Chapter Content Generation

The final step in the process is invoking the LLM with the constructed prompt to generate the chapter content.

### Generation Function

```python
def generate_chapter_draft(
    api_key: str,                         # LLM API key
    base_url: str,                        # API base URL
    model_name: str,                      # Model name (e.g., "gpt-4o-mini")
    filepath: str,                        # Project file path
    novel_number: int,                    # Chapter number
    word_number: int,                     # Target word count
    temperature: float,                   # Creativity parameter
    user_guidance: str,                   # User's specific guidance
    characters_involved: str,             # Character specifications
    key_items: str,                       # Key items for the chapter
    scene_location: str,                  # Scene location
    time_constraint: str,                 # Time constraints
    embedding_api_key: str,               # Embedding API key
    embedding_url: str,                   # Embedding API URL
    embedding_interface_format: str,      # Embedding API format
    embedding_model_name: str,            # Embedding model name
    embedding_retrieval_k: int = 2,       # Number of contexts to retrieve
    interface_format: str = "openai",     # LLM API format
    max_tokens: int = 2048,               # Maximum tokens
    timeout: int = 600,                   # Timeout in seconds
    custom_prompt_text: str = None        # User-edited prompt
) -> str:
    # Function implementation...
```

### Output Management

The generated chapter:
1. Is cleaned to remove potential artifacts from the LLM's response
2. Is saved to the chapters directory as `chapter_{novel_number}.txt`
3. Is returned to the UI for display and potential editing

Sources: [novel_generator/chapter.py:513-586]()

## Integration with Larger System

The chapter generation subsystem integrates with the novel generator's wider ecosystem through clearly defined interfaces.

### Position in Novel Generation Pipeline

```mermaid
flowchart LR
    subgraph "Novel Creation Pipeline"
        direction LR
        NAG["Novel Architecture\nGeneration"] --> CBG["Chapter Blueprint\nGeneration"]
        CBG --> CG["Chapter\nGeneration"]
        CG --> CF["Chapter Finalization\nand Consistency"]
    end

    subgraph "Chapter Generation Internals"
        direction TB
        BCP["build_chapter_prompt()"]
        GCD["generate_chapter_draft()"]
        KR["Knowledge Retrieval"]
        PS["Previous State Integration"]
        BCP --> KR
        BCP --> PS
        KR --> GCD
        PS --> GCD
    end

    CBG --> BCP
    GCD --> CF
```

The chapter generation system:
1. Consumes outputs from the architecture and blueprint generation stages
2. Produces draft chapters that serve as inputs to the finalization stage
3. Maintains narrative consistency by integrating historical context and knowledge

Sources: [novel_generator/chapter.py:513-586](), [ui/generation_handlers.py:115-300]()

## API Reference

The chapter generation subsystem exposes the following key functions:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `build_chapter_prompt()` | Constructs the chapter generation prompt | `api_key`, `filepath`, `novel_number`, `user_guidance`, etc. |
| `generate_chapter_draft()` | Generates chapter draft using LLM | `api_key`, `filepath`, `novel_number`, `custom_prompt_text`, etc. |
| `summarize_recent_chapters()` | Creates summaries of recent chapters | `chapters_text_list`, `novel_number`, `chapter_info`, etc. |
| `get_filtered_knowledge_context()` | Retrieves and filters knowledge | `chapter_info`, `retrieved_texts` |
| `generate_chapter_draft_ui()` | UI handler for chapter generation | UI context and parameters |

Sources: [novel_generator/chapter.py:41-135](), [novel_generator/chapter.py:215-270](), [novel_generator/chapter.py:272-511](), [novel_generator/chapter.py:513-586](), [ui/generation_handlers.py:115-300]()

---

# Page: Chapter Finalization and Consistency

# Chapter Finalization and Consistency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- consistency_checker.py
- novel_generator/finalization.py
- ui/generation_handlers.py
- ui/main_window.py

</details>



This page documents the finalization and consistency checking processes that occur after chapter generation in the AI Novel Generator system. These processes ensure that each completed chapter maintains narrative coherence, updates the novel's state, and is properly integrated into the knowledge base to inform future chapter generation. For details on the chapter generation process itself, see [Chapter Generation](#4.3).

## 1. Overview

After a chapter draft is generated, two critical processes occur:

1. **Chapter Finalization**: Updates global novel state, character state, and integrates the chapter content into the vector store
2. **Consistency Checking**: Validates the chapter against previously established facts and narrative elements

```mermaid
flowchart TD
    subgraph "Chapter Finalization Process"
        direction LR
        ChapterDraft["Draft Chapter Content"] --> Finalization["Chapter Finalization"]
        Finalization --> UpdatedGlobalSummary["Updated Global Summary"]
        Finalization --> UpdatedCharacterState["Updated Character State"]
        Finalization --> UpdatedVectorStore["Updated Vector Store"]
    end

    subgraph "Consistency Checking Process"
        direction LR
        FinalChapter["Finalized Chapter"] --> ConsistencyChecker["Consistency Checker"]
        GlobalSummary["Global Summary"] --> ConsistencyChecker
        CharacterState["Character State"] --> ConsistencyChecker
        PlotArcs["Plot Arcs/Unresolved Conflicts"] --> ConsistencyChecker
        ConsistencyChecker --> ConsistencyReport["Consistency Report"]
    end

    ChapterDraft --> |"If too short"| Enrichment["Chapter Enrichment"]
    Enrichment --> Finalization
    FinalChapter --> |"Optional"| ConsistencyChecker
    ConsistencyReport --> |"Issues Found"| RevisionProcess["Revision Process"]
```

Sources: [novel_generator/finalization.py:15-90](), [consistency_checker.py:26-72]()

## 2. Chapter Finalization

Chapter finalization transforms a draft chapter into a final one by updating the novel's global state, ensuring all narrative elements remain coherent across chapters, and making the chapter content available for future context retrieval.

### 2.1 Process Components

```mermaid
classDiagram
    class "finalize_chapter()" {
        -novel_number: int
        -word_number: int
        -LLM parameters
        -Embedding parameters
        +Update global summary
        +Update character state
        +Update vector store
    }
    
    class "enrich_chapter_text()" {
        -chapter_text: str
        -word_number: int
        -LLM parameters
        +Return enriched text
    }
    
    class "update_vector_store()" {
        -new_chapter: str
        -filepath: str
        -embedding_adapter: EmbeddingAdapter
        +Add chapter to vector DB
    }
    
    "finalize_chapter()" ..> "update_vector_store()" : calls
    "finalize_chapter()" ..> "invoke_with_cleaning()" : calls
    "enrich_chapter_text()" ..> "invoke_with_cleaning()" : calls
```

Sources: [novel_generator/finalization.py:15-90]()

### 2.2 Global Summary Updates

The finalization process updates the novel's global summary by:

1. Reading the existing global summary file
2. Creating a prompt with the new chapter and existing summary
3. Generating an updated summary that incorporates the new chapter's events
4. Saving the updated summary to `global_summary.txt`

The summary request prompt combines the old summary with the new chapter content:

```
Based on the following chapter and the existing global summary, 
please provide an updated global summary that incorporates the 
new developments from this chapter:

Chapter Content:
{chapter_text}

Current Global Summary:
{global_summary}
```

Sources: [novel_generator/finalization.py:42-64]()

### 2.3 Character State Updates

Similar to the global summary update, character states are updated by:

1. Reading the existing character states file
2. Creating a prompt with the new chapter and existing character states
3. Generating updated character states that reflect character development in the new chapter
4. Saving the updated character states to `character_state.txt`

Sources: [novel_generator/finalization.py:65-72]()

### 2.4 Vector Store Updates

The finalization process also ensures that each finalized chapter is added to the vector database:

1. Creating an embedding adapter based on configured parameters
2. Updating the vector store with the new chapter content
3. Making the chapter content available for context retrieval in future chapter generation

Sources: [novel_generator/finalization.py:78-87]()

### 2.5 Chapter Enrichment

If a chapter is detected to be too short (less than 70% of the target word count), the system can first apply enrichment before finalization:

```mermaid
flowchart TD
    ChapterContent["Chapter Content"] --> WordCountCheck{"Length < 70% of Target?"}
    WordCountCheck -->|"Yes"| UserConfirm{"User Confirms Enrichment?"}
    UserConfirm -->|"Yes"| EnrichContent["Enrich Chapter Content"]
    UserConfirm -->|"No"| SkipEnrichment["Skip Enrichment"]
    WordCountCheck -->|"No"| SkipEnrichment
    EnrichContent --> Finalization["Finalize Chapter"]
    SkipEnrichment --> Finalization
```

The enrichment process uses the LLM to expand the chapter content while maintaining narrative coherence:

```
The following chapter text is too short. Please expand it to make it more substantive, 
aiming for approximately {word_number} words, while maintaining story coherence:

Original Content:
{chapter_text}
```

Sources: [ui/generation_handlers.py:339-356](), [novel_generator/finalization.py:91-119]()

## 3. Consistency Checking

The consistency checking system validates a chapter against previously established facts, character developments, and plot elements to identify potential inconsistencies or plot holes.

### 3.1 Process Overview

```mermaid
flowchart LR
    subgraph "Inputs"
        NS["Novel Setting"]
        CS["Character State"]
        GS["Global Summary"]
        PA["Plot Arcs"]
        CT["Chapter Text"]
    end

    subgraph "Consistency Checker"
        FormPrompt["Format Consistency Prompt"]
        InvokeLLM["Invoke LLM"]
    end

    subgraph "Output"
        CR["Consistency Report"]
    end

    NS --> FormPrompt
    CS --> FormPrompt
    GS --> FormPrompt
    PA --> FormPrompt
    CT --> FormPrompt
    FormPrompt --> InvokeLLM
    InvokeLLM --> CR
```

Sources: [consistency_checker.py:26-72]()

### 3.2 Consistency Validation Criteria

The consistency checker evaluates a chapter against several key elements:

1. **Novel Setting**: Core world-building rules and established setting details
2. **Character State**: Current state of all characters, including personality traits, abilities, relationships
3. **Global Summary**: Major events that have occurred in previous chapters
4. **Plot Arcs**: Unresolved conflicts or important plot points that should be addressed
5. **Chapter Text**: The content being validated

The system uses a specialized prompt to check for:
- Contradictions with previously established facts
- Character actions inconsistent with their established personalities
- Timeline inconsistencies
- Neglected plot arcs or unresolved conflicts

Sources: [consistency_checker.py:6-24]()

### 3.3 Integration with User Interface

The consistency checking is exposed in the UI through the `do_consistency_check` function, which:

1. Retrieves the appropriate chapter file
2. Loads all necessary context files (global_summary.txt, character_state.txt)
3. Calls the `check_consistency` function
4. Displays the consistency report to the user

Sources: [ui/generation_handlers.py:386-432]()

## 4. User Interface Integration

Both finalization and consistency checking are integrated into the novel generator's user interface:

```mermaid
sequenceDiagram
    participant User
    participant UI as "UI Components"
    participant Handlers as "Generation Handlers"
    participant Core as "Core Functions"
    participant Storage as "File Storage"
    participant VectorDB as "Vector Database"

    User->>UI: Clicks "Finalize Chapter" button
    UI->>Handlers: Call finalize_chapter_ui()
    Handlers->>UI: Confirm finalization
    UI->>Handlers: Confirmation received
    
    Note over Handlers: Check if chapter is too short
    
    alt Chapter is too short
        Handlers->>UI: Ask about enrichment
        UI->>Handlers: Confirm enrichment
        Handlers->>Core: Call enrich_chapter_text()
        Core->>Handlers: Return enriched text
        Handlers->>UI: Update text display
    end
    
    Handlers->>Storage: Save chapter text
    Handlers->>Core: Call finalize_chapter()
    
    Core->>Storage: Read existing summary/states
    Core->>Core: Generate updated summary
    Core->>Core: Generate updated character state
    Core->>Storage: Save updated summary/states
    Core->>VectorDB: Update vector store
    
    Core->>Handlers: Finalization complete
    Handlers->>UI: Update UI with success message
    
    User->>UI: Clicks "Check Consistency" button
    UI->>Handlers: Call do_consistency_check()
    Handlers->>Storage: Read chapter and context files
    Handlers->>Core: Call check_consistency()
    Core->>Handlers: Return consistency report
    Handlers->>UI: Display consistency report
```

Sources: [ui/generation_handlers.py:302-384](), [ui/generation_handlers.py:386-432]()

### 4.1 User Interface Components

The user interface provides explicit buttons for finalization and consistency checking in the chapter generation tab:

| UI Component | Function | Description |
|--------------|----------|-------------|
| `btn_finalize_chapter` | `finalize_chapter_ui()` | Finalizes the current chapter, updating global novel state |
| `btn_check_consistency` | `do_consistency_check()` | Performs consistency check and displays results |

When a chapter is too short, the UI also provides a dialog to confirm chapter enrichment:

```
当前章节字数 ({len(edited_text)}) 低于目标字数({word_number})的70%，是否要尝试扩写？
```

Sources: [ui/generation_handlers.py:339-356]()

## 5. Technical Implementation

### 5.1 Key Functions and Parameters

#### finalize_chapter
```python
def finalize_chapter(
    novel_number: int,          # Chapter number to finalize
    word_number: int,           # Target word count
    api_key: str,               # LLM API key
    base_url: str,              # LLM API base URL
    model_name: str,            # LLM model name
    temperature: float,         # LLM temperature
    filepath: str,              # Project filepath
    embedding_api_key: str,     # Embedding API key
    embedding_url: str,         # Embedding API URL
    embedding_interface_format: str,  # Embedding API format
    embedding_model_name: str,  # Embedding model name
    interface_format: str,      # LLM interface format
    max_tokens: int,            # LLM max tokens
    timeout: int = 600          # Request timeout
)
```

Sources: [novel_generator/finalization.py:15-37]()

#### check_consistency
```python
def check_consistency(
    novel_setting: str,         # Novel setting details
    character_state: str,       # Character state info
    global_summary: str,        # Global summary content
    chapter_text: str,          # Chapter content to check
    api_key: str,               # LLM API key
    base_url: str,              # LLM API base URL
    model_name: str,            # LLM model name
    temperature: float = 0.3,   # LLM temperature (lower for factual)
    plot_arcs: str = "",        # Optional plot arcs/unresolved conflicts
    interface_format: str = "OpenAI",  # LLM interface format
    max_tokens: int = 2048,     # LLM max tokens
    timeout: int = 600          # Request timeout
) -> str:                       # Returns consistency report
```

Sources: [consistency_checker.py:26-39]()

### 5.2 File Structure and Storage

The finalization and consistency checking processes interact with several key files:

| File | Purpose |
|------|---------|
| `{filepath}/chapters/chapter_{novel_number}.txt` | Stores the finalized chapter content |
| `{filepath}/global_summary.txt` | Contains the continuously updated global summary |
| `{filepath}/character_state.txt` | Contains the current state of all characters |
| `{filepath}/vectorstore/` | Directory containing the vector database for context retrieval |

Sources: [novel_generator/finalization.py:36-44](), [ui/generation_handlers.py:404-405]()

## 6. Integration with Novel Generation Workflow

The chapter finalization and consistency processes are critical steps in the novel generation workflow:

```mermaid
flowchart TD
    subgraph "Novel Architecture"
        CoreSeed["Generate Core Seed"]
        CharDynamics["Character Dynamics"]
        WorldBuilding["World Building"]
        PlotArch["Plot Architecture"]
    end
    
    subgraph "Chapter Creation Loop"
        Blueprint["Create Chapter Blueprint"]
        Draft["Generate Chapter Draft"]
        Edit["Edit Chapter"]
        Consistency["Check Consistency"]
        Finalize["Finalize Chapter"]
    end
    
    CoreSeed --> CharDynamics
    CharDynamics --> WorldBuilding
    WorldBuilding --> PlotArch
    PlotArch --> Blueprint
    
    Blueprint --> Draft
    Draft --> Edit
    Edit --> Consistency
    Consistency -->|"Issues Found"| Edit
    Consistency -->|"No Issues"| Finalize
    Finalize -->|"More Chapters"| Blueprint
    Finalize -->|"All Chapters Done"| Complete["Complete Novel"]
    
    Finalize -->|"Updates"| GlobalState["Global State"]
    GlobalState -->|"Informs"| Draft
```

The finalization and consistency checking steps ensure that:

1. Each completed chapter contributes to the overall narrative
2. Character development is tracked and maintained
3. The vector database is continuously updated to provide relevant context
4. Narrative inconsistencies are caught and can be addressed
5. The novel maintains coherence across all chapters

Sources: [ui/generation_handlers.py:302-384](), [ui/generation_handlers.py:386-432](), [novel_generator/finalization.py:15-90]()

---

In summary, the chapter finalization and consistency checking subsystems work together to ensure narrative coherence, maintain global state, and prepare the system for generating the next chapter in the novel, creating a continuous feedback loop that improves the quality and coherence of the generated novel.

---

# Page: Vector Database and Knowledge Management

# Vector Database and Knowledge Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- embedding_adapters.py
- novel_generator/finalization.py
- novel_generator/knowledge.py
- ui/config_tab.py

</details>



## Purpose and Scope

This document details the vector database and knowledge management components of the AI Novel Generator system. These components are responsible for storing, retrieving, and managing contextual information throughout the novel generation process. The vector database serves as the system's memory, allowing it to maintain consistency across chapters by providing relevant context when needed.

For information about the overall novel generation process, see [Novel Generation Process](#4) and for information about how chapters are generated, see [Chapter Generation](#4.3).

## System Architecture Overview

The vector database and knowledge management subsystem integrates with the overall novel generation pipeline primarily during two phases:

1. **Context retrieval during chapter generation** - When generating new chapters, the system retrieves relevant prior context
2. **Knowledge update after chapter finalization** - When chapters are finalized, their content is embedded and stored

```mermaid
flowchart TD
    subgraph "Vector Database and Knowledge Management"
        VectorStore[("Vector Store")]
        EmbeddingAdapter["Embedding Adapter"]
        KnowledgeImport["Knowledge Import"]
        ContentSplitter["Content Splitter"]
        VectorRetrieval["Vector Retrieval"]
    end

    subgraph "External Components"
        ChapterGenerator["Chapter Generator"]
        ChapterFinalization["Chapter Finalization"]
        ExternalKnowledge["External Knowledge Files"]
    end

    ExternalKnowledge -->|"Import"| KnowledgeImport
    KnowledgeImport -->|"Split content"| ContentSplitter
    ContentSplitter -->|"Embed segments"| EmbeddingAdapter
    EmbeddingAdapter -->|"Store embeddings"| VectorStore
    
    ChapterGenerator -->|"Query for context"| VectorRetrieval
    VectorRetrieval -->|"Retrieve similar content"| VectorStore
    VectorStore -->|"Return relevant context"| ChapterGenerator
    
    ChapterFinalization -->|"Update with new chapter"| EmbeddingAdapter
    EmbeddingAdapter -->|"Store new embeddings"| VectorStore
```

Sources: [novel_generator/finalization.py:75-87](), [novel_generator/knowledge.py:46-88]()

## Embedding Adapters

The system uses an adapter pattern to support multiple embedding models from different vendors. All embedding adapters implement the `BaseEmbeddingAdapter` interface with two key methods:
- `embed_documents()` - For embedding multiple texts
- `embed_query()` - For embedding a single query text

```mermaid
classDiagram
    class BaseEmbeddingAdapter {
        <<interface>>
        +embed_documents(texts: List[str]): List[List[float]]
        +embed_query(query: str): List[float]
    }
    
    BaseEmbeddingAdapter <|-- OpenAIEmbeddingAdapter
    BaseEmbeddingAdapter <|-- AzureOpenAIEmbeddingAdapter
    BaseEmbeddingAdapter <|-- OllamaEmbeddingAdapter
    BaseEmbeddingAdapter <|-- MLStudioEmbeddingAdapter
    BaseEmbeddingAdapter <|-- GeminiEmbeddingAdapter
    BaseEmbeddingAdapter <|-- SiliconFlowEmbeddingAdapter
    
    class EmbeddingFactory {
        +create_embedding_adapter(interface_format, api_key, base_url, model_name): BaseEmbeddingAdapter
    }
    
    EmbeddingFactory --> BaseEmbeddingAdapter: creates
```

Sources: [embedding_adapters.py:22-31](), [embedding_adapters.py:290-313]()

### Supported Embedding Models

The system supports the following embedding providers:

| Provider | Implementation | Configuration Notes |
|----------|---------------|---------------------|
| OpenAI | `OpenAIEmbeddingAdapter` | Uses OpenAI API for embeddings |
| Azure OpenAI | `AzureOpenAIEmbeddingAdapter` | Integrates with Azure-hosted OpenAI |
| Ollama | `OllamaEmbeddingAdapter` | Uses local Ollama service |
| ML Studio | `MLStudioEmbeddingAdapter` | Works with LM Studio |
| Gemini | `GeminiEmbeddingAdapter` | Integrates with Google's Gemini API |
| SiliconFlow | `SiliconFlowEmbeddingAdapter` | Cloud-based embedding service |

Sources: [embedding_adapters.py:32-288]()

### Configuration in UI

Embedding models are configured in the UI's "Embedding settings" tab with the following parameters:

1. **Embedding API Key** - Authentication token
2. **Embedding Interface Format** - Selection of embedding provider
3. **Embedding Base URL** - API endpoint
4. **Embedding Model Name** - Model identifier  
5. **Retrieval Top-K** - Number of most similar contexts to retrieve

```mermaid
sequenceDiagram
    User->>ConfigUI: Configure embedding settings
    ConfigUI->>ConfigManager: Save settings
    ConfigManager->>ConfigFile: Write to config.json
    
    Note over User,ConfigFile: During novel generation:
    
    ChapterGenerator->>ConfigManager: Request embedding config
    ConfigManager->>EmbeddingFactory: Create embedding adapter
    EmbeddingFactory->>BaseEmbeddingAdapter: Instantiate specific adapter
    BaseEmbeddingAdapter->>VectorStore: Perform embedding operations
```

Sources: [ui/config_tab.py:159-227]()

## Vector Store Operations

The vector store serves as the system's memory for semantic search and retrieval. It provides the following core functions:

### Initialization and Loading

Vector stores are initialized with initial content or loaded from disk if already existing:

```mermaid
flowchart TD
    Start["Start Vector Store Operation"] --> CheckExists{"Vector Store\nExists?"}
    CheckExists -->|"Yes"| LoadStore["Load Vector Store\nfrom Disk"]
    CheckExists -->|"No"| CreateStore["Create New Vector Store"]
    CreateStore --> EmbedContent["Embed Initial Content"]
    EmbedContent --> SaveStore["Save Vector Store to Disk"]
    LoadStore --> EndLoad["Return Loaded Vector Store"]
    SaveStore --> EndSave["Return New Vector Store"]
```

Sources: [novel_generator/knowledge.py:72-87]()

### Updating with New Content

When chapters are finalized, their content is embedded and added to the vector store:

```mermaid
flowchart TD
    FinalizeChapter["finalize_chapter()"] --> UpdateSummary["Update Global Summary"]
    UpdateSummary --> UpdateCharacterState["Update Character State"]
    UpdateCharacterState --> CreateAdapter["Create Embedding Adapter"]
    CreateAdapter --> UpdateVectorStore["update_vector_store()"]
    UpdateVectorStore --> EmbedChapter["Embed Chapter Content"]
    EmbedChapter --> AddToStore["Add Embeddings to Vector Store"]
    AddToStore --> SaveStore["Save Updated Vector Store"]
```

Sources: [novel_generator/finalization.py:15-89]()

## Knowledge Import

The system can import external knowledge files to enhance the context available during novel generation.

### Content Splitting Strategy

Before importing knowledge, content is split into manageable segments using the `advanced_split_content` function:

1. The content is split into sentences using NLTK
2. Sentences are grouped into segments not exceeding a maximum length
3. Each segment is preserved as a coherent unit of text

```mermaid
flowchart TD
    Start["advanced_split_content()"] --> SplitSentences["Split content into sentences"]
    SplitSentences --> InitSegments["Initialize empty segments list"]
    InitSegments --> LoopSentences["Process each sentence"]
    LoopSentences --> CheckLength{"Current segment\n+ sentence > max_length?"}
    CheckLength -->|"Yes"| AddSegment["Add current segment to final list"]
    AddSegment --> ResetSegment["Reset current segment with this sentence"]
    CheckLength -->|"No"| AppendSentence["Append sentence to current segment"]
    ResetSegment --> ContinueLoop["Continue to next sentence"]
    AppendSentence --> ContinueLoop
    ContinueLoop --> LoopSentences
    LoopSentences -->|"All sentences processed"| FinalCheck{"Any remaining\nsegment?"}
    FinalCheck -->|"Yes"| AddFinal["Add final segment to list"]
    FinalCheck -->|"No"| Return["Return segments list"]
    AddFinal --> Return
```

Sources: [novel_generator/knowledge.py:20-46]()

### Knowledge Import Workflow

The knowledge import process follows these steps:

1. Read the knowledge file content
2. Split the content into manageable segments
3. Create or load the vector store
4. Embed the segments and add them to the vector store

```mermaid
flowchart TD
    Start["import_knowledge_file()"] --> CheckFile{"File exists?"}
    CheckFile -->|"No"| LogError["Log warning and exit"]
    CheckFile -->|"Yes"| ReadContent["Read file content"]
    ReadContent --> CheckEmpty{"Content empty?"}
    CheckEmpty -->|"Yes"| LogEmpty["Log warning and exit"]
    CheckEmpty -->|"No"| SplitContent["Split content into paragraphs"]
    SplitContent --> CreateAdapter["Create embedding adapter"]
    CreateAdapter --> LoadStore["Load vector store"]
    LoadStore --> CheckStoreExists{"Store exists?"}
    CheckStoreExists -->|"No"| InitStore["Initialize new vector store"]
    CheckStoreExists -->|"Yes"| CreateDocs["Create Document objects"]
    CreateDocs --> AddToStore["Add documents to store"]
    InitStore --> LogSuccess1["Log success (new store)"]
    AddToStore --> LogSuccess2["Log success (append)"]
```

Sources: [novel_generator/knowledge.py:48-87]()

## Integration with Novel Generation

The vector database and knowledge management components are seamlessly integrated into the novel generation process to maintain consistency and coherence.

### Context Retrieval During Chapter Generation

When generating a new chapter, the system:

1. Embeds the current query or context
2. Searches the vector store for similar content
3. Retrieves the top-K most similar passages
4. Incorporates this context into the prompt for the LLM

```mermaid
flowchart TD
    ChapterGen["Chapter Generation"] --> PrepareContext["Prepare context query"]
    PrepareContext --> EmbedQuery["Embed query using adapter"]
    EmbedQuery --> SearchVector["Search vector store for similar content"]
    SearchVector --> RetrieveTopK["Retrieve top-K most similar passages"]
    RetrieveTopK --> FilterRelevant["Filter for most relevant context"]
    FilterRelevant --> BuildPrompt["Build prompt with retrieved context"]
    BuildPrompt --> InvokeLLM["Invoke LLM for chapter generation"]
```

### Chapter Finalization and Vector Store Update

After generating a chapter, the finalization process:

1. Updates the global summary and character state
2. Embeds the new chapter content
3. Adds these embeddings to the vector store
4. Saves the updated vector store

This creates a continuous feedback loop where each new chapter contributes to the context available for future chapters.

```mermaid
flowchart TD
    FinishChapter["Chapter Finalization"] --> UpdateGlobal["Update global summary"]
    UpdateGlobal --> UpdateCharacters["Update character state"]
    UpdateCharacters --> CreateAdapter["Create embedding adapter"]
    CreateAdapter --> CallUpdateVector["Call update_vector_store()"]
    CallUpdateVector --> EmbedChapter["Embed chapter content"]
    EmbedChapter --> AddToStore["Add embeddings to vector store"]
    AddToStore --> SaveVectorStore["Save updated vector store"]
```

Sources: [novel_generator/finalization.py:15-89]()

## Technical Implementation Details

### Vector Store Format

The system uses a file-based vector store implementation where:

1. The vector embeddings are stored in a binary format
2. The original text content is maintained alongside embeddings
3. Both similarity search and exact match lookups are supported

### Embedding Dimensionality

Different embedding models produce vectors of different dimensions:

| Model | Typical Dimensions | Notes |
|-------|-------------------|-------|
| OpenAI Embeddings | 1536 | For text-embedding-ada-002 |
| Ollama | Varies by model | Typically 768-4096 |
| Gemini | 768 | For text-embedding-004 |

### Retrieval Strategies

The system uses semantic similarity search with a configurable top-K parameter to control how many similar passages to retrieve. This parameter can be adjusted in the UI based on the desired amount of context.

## Conclusion

The Vector Database and Knowledge Management components form a critical part of the AI Novel Generator system. They provide the memory and context retrieval capabilities that enable the system to maintain consistency and coherence across chapters, leveraging embeddings to capture semantic relationships between different parts of the novel.

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config_manager.py
- embedding_adapters.py
- llm_adapters.py
- requirements.txt
- tooltips.py
- ui/config_tab.py
- utils.py

</details>



The AI Novel Generator allows extensive configuration of its language model and embedding capabilities to support different AI providers, model types, and performance parameters. This page documents how to configure the system properly to work with various LLM and embedding model providers.

For information about the overall system architecture, see [System Architecture](#2), and for details on novel generation process, see [Novel Generation Process](#4).

## Configuration Overview

The configuration system allows users to:

1. Configure large language model (LLM) settings for text generation
2. Configure embedding model settings for semantic search 
3. Test configurations to ensure connectivity
4. Save and load configurations between sessions

```mermaid
flowchart TD
    subgraph "Configuration Management"
        ConfigUI["Configuration UI"]
        ConfigFile["config.json"]
        ConfigManager["Config Manager"]
    end

    subgraph "Adapter Creation"
        LLMFactory["LLMFactory\ncreate_llm_adapter()"]
        EmbeddingFactory["EmbeddingFactory\ncreate_embedding_adapter()"]
    end

    subgraph "Model Adapters"
        LLMAdapter["BaseLLMAdapter"]
        EmbeddingAdapter["BaseEmbeddingAdapter"]
    end

    ConfigUI -- "Save settings" --> ConfigManager
    ConfigManager -- "Save to disk" --> ConfigFile
    ConfigFile -- "Load from disk" --> ConfigManager
    ConfigManager -- "Load settings" --> ConfigUI
    
    ConfigManager -- "LLM parameters" --> LLMFactory
    ConfigManager -- "Embedding parameters" --> EmbeddingFactory
    
    LLMFactory -- "Creates" --> LLMAdapter
    EmbeddingFactory -- "Creates" --> EmbeddingAdapter
    
    LLMAdapter --> NovelGeneration["Novel Generation Process"]
    EmbeddingAdapter --> NovelGeneration
```

Sources: [llm_adapters.py:341-376](), [embedding_adapters.py:290-313](), [config_manager.py:10-28](), [ui/config_tab.py:35-47]()

## Configuration Interface

The configuration interface is accessed through the main application's Configuration tab. It consists of two sub-tabs:

1. **LLM Model settings**: For configuring the large language model used for text generation
2. **Embedding settings**: For configuring the embedding model used for vector search

Each tab contains fields for API keys, model selection, and performance parameters. The bottom of the configuration panel includes buttons to save configurations to a file and load them into the application.

```mermaid
classDiagram
    class ConfigTab {
        +build_config_tabview()
        +build_ai_config_tab()
        +build_embeddings_config_tab()
        +load_config_btn()
        +save_config_btn()
    }
    
    class ConfigManager {
        +load_config(config_file: str): dict
        +save_config(config_data: dict, config_file: str): bool
        +test_llm_config()
        +test_embedding_config()
    }
    
    ConfigTab --> ConfigManager: uses
    
    note for ConfigTab "UI component that collects\nuser config settings"
    note for ConfigManager "Handles saving/loading\nconfigurations"
```

Sources: [ui/config_tab.py:35-58](), [config_manager.py:10-28]()

## LLM Model Configuration

The LLM (Large Language Model) configuration allows you to specify which AI model provider and model to use for novel generation.

### Supported LLM Providers

The system supports the following LLM providers through adapter patterns:

| Provider | Interface Format | Base URL Example | Notes |
|----------|------------------|------------------|-------|
| OpenAI | "openai" | https://api.openai.com/v1 | GPT models |
| DeepSeek | "deepseek" | https://api.deepseek.com/v1 | DeepSeek models |
| Azure OpenAI | "azure openai" | https://[endpoint].openai.azure.com/openai/deployments/[model]/chat/completions?api-version=2024-08-01-preview | Azure-hosted OpenAI |
| Azure AI | "azure ai" | https://[endpoint].services.ai.azure.com/models/chat/completions?api-version=2024-05-01-preview | Azure AI models |
| Ollama | "ollama" | http://localhost:11434/v1 | Local open-source models |
| ML Studio | "ml studio" | http://localhost:1234/v1 | Local model studio |
| Gemini | "gemini" | (Not applicable) | Google's Gemini API |
| Aliyun Bailian | "阿里云百炼" | https://dashscope.aliyuncs.com/compatible-mode/v1 | Aliyun's LLM service |
| Volcano Engine | "火山引擎" | Provider-specific | Bytedance's LLM service |
| Silicon Flow | "硅基流动" | https://api.siliconflow.cn/v1 | Silicon Flow service |

### LLM Configuration Parameters

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| API Key | Authentication key for the LLM provider | Empty | Required for most providers except some local ones |
| Base URL | Service endpoint URL | Provider-specific | Varies by provider |
| Model Name | Name of the specific model to use | Provider-specific | e.g., "gpt-4o", "deepseek-chat" |
| Temperature | Randomness of responses (0.0-2.0) | 0.7 | Lower = more deterministic |
| Max Tokens | Maximum tokens per response | 8192 | Limits response length |
| Timeout | Timeout for API requests in seconds | 600 | Prevents hanging on slow responses |

Sources: [llm_adapters.py:33-339](), [ui/config_tab.py:60-157](), [tooltips.py:5-20]()

## Embedding Model Configuration

Embedding models convert text into vector representations for semantic search and context retrieval during novel generation.

### Supported Embedding Providers

| Provider | Interface Format | Base URL Example | Notes |
|----------|------------------|------------------|-------|
| OpenAI | "openai" | https://api.openai.com/v1 | OpenAI embeddings |
| Azure OpenAI | "azure openai" | https://[endpoint].openai.azure.com/openai/deployments/[model]/embeddings?api-version=2023-05-15 | Azure-hosted OpenAI |
| Ollama | "ollama" | http://localhost:11434/api | Local embeddings |
| ML Studio | "ml studio" | http://localhost:1234/v1 | Local embedding models |
| Gemini | "gemini" | https://generativelanguage.googleapis.com/v1beta/ | Google's embedding models |
| Silicon Flow | "siliconflow" | https://api.siliconflow.cn/v1/embeddings | SiliconFlow embedding service |

### Embedding Configuration Parameters

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| Embedding API Key | Authentication key for the embedding provider | Empty | May be the same as LLM key for some providers |
| Embedding Base URL | Service endpoint URL | Provider-specific | Varies by provider |
| Embedding Model Name | Name of the embedding model | Provider-specific | e.g., "text-embedding-ada-002" |
| Retrieval Top-K | Number of similar context chunks to retrieve | 4 | Higher = more context but potentially less relevant |

Sources: [embedding_adapters.py:22-289](), [ui/config_tab.py:159-227](), [tooltips.py:21-25]()

## Configuration Storage and Testing

### Configuration File Structure

The system stores configuration in a JSON file (`config.json`) with the following structure:

```json
{
  "last_interface_format": "OpenAI",
  "last_embedding_interface_format": "OpenAI",
  "llm_configs": {
    "OpenAI": {
      "api_key": "sk-...",
      "base_url": "https://api.openai.com/v1",
      "model_name": "gpt-4o-mini",
      "temperature": 0.7,
      "max_tokens": 8192,
      "timeout": 600
    },
    "DeepSeek": {
      /* Similar structure for other LLM providers */
    }
  },
  "embedding_configs": {
    "OpenAI": {
      "api_key": "sk-...",
      "base_url": "https://api.openai.com/v1",
      "model_name": "text-embedding-ada-002",
      "retrieval_k": 4
    }
    /* Other embedding providers */
  },
  "other_params": {
    /* Novel generation parameters */
  }
}
```

### Configuration Testing

The system provides functionality to test both LLM and embedding configurations before use:

```mermaid
sequenceDiagram
    participant User
    participant ConfigUI as "Configuration UI"
    participant ConfigManager as "Config Manager"
    participant Adapter as "LLM/Embedding Adapter"
    participant AI as "AI Provider API"

    User->>ConfigUI: Enter configuration
    User->>ConfigUI: Click "Test Configuration"
    ConfigUI->>ConfigManager: test_llm_config() or test_embedding_config()
    ConfigManager->>Adapter: Create adapter with config
    
    alt Test LLM
        Adapter->>AI: invoke("Please reply 'OK'")
        AI->>Adapter: Response
    else Test Embedding
        Adapter->>AI: embed_query("Test text")
        AI->>Adapter: Vector
    end
    
    Adapter->>ConfigManager: Result
    ConfigManager->>ConfigUI: Display success/failure
    ConfigUI->>User: Show test result
```

Sources: [config_manager.py:29-79](), [ui/config_tab.py:225-226, 156-157]()

## Adapter Pattern Implementation

The system uses the adapter pattern to provide a unified interface to different AI model providers:

```mermaid
classDiagram
    class BaseLLMAdapter {
        <<abstract>>
        +invoke(prompt: str): str
    }
    
    class BaseEmbeddingAdapter {
        <<abstract>>
        +embed_documents(texts: List[str]): List[List[float]]
        +embed_query(query: str): List[float]
    }
    
    class LLMFactory {
        +create_llm_adapter(interface_format, params...): BaseLLMAdapter
    }
    
    class EmbeddingFactory {
        +create_embedding_adapter(interface_format, params...): BaseEmbeddingAdapter
    }
    
    BaseLLMAdapter <|-- OpenAIAdapter
    BaseLLMAdapter <|-- GeminiAdapter
    BaseLLMAdapter <|-- OllamaAdapter
    BaseLLMAdapter <|-- AzureOpenAIAdapter
    BaseLLMAdapter <|-- DeepSeekAdapter
    BaseLLMAdapter <|-- OtherAdapters
    
    BaseEmbeddingAdapter <|-- OpenAIEmbeddingAdapter
    BaseEmbeddingAdapter <|-- OllamaEmbeddingAdapter
    BaseEmbeddingAdapter <|-- AzureOpenAIEmbeddingAdapter
    BaseEmbeddingAdapter <|-- OtherEmbeddingAdapters
    
    LLMFactory --> BaseLLMAdapter: creates
    EmbeddingFactory --> BaseEmbeddingAdapter: creates
    
    class NovelGenerator {
        -llm_adapter: BaseLLMAdapter
        -embedding_adapter: BaseEmbeddingAdapter
    }
    
    NovelGenerator --> BaseLLMAdapter: uses
    NovelGenerator --> BaseEmbeddingAdapter: uses
```

Sources: [llm_adapters.py:33-39, 341-376](), [embedding_adapters.py:22-31, 290-313]()

## Requirements and Dependencies

To use the configuration system with all supported AI providers, ensure you have the required dependencies installed:

```
# Core dependencies
customtkinter
requests
typing-extensions

# LLM integration
openai
google-generativeai
azure-ai-inference
langchain-openai
langchain-core
langchain-community

# Storage
chromadb
```

The full list of requirements can be found in the requirements.txt file.

Sources: [requirements.txt:1-67]()

## Troubleshooting Configuration Issues

Common configuration issues and solutions:

| Issue | Possible Causes | Solution |
|-------|----------------|----------|
| Authentication errors | Invalid API key | Verify API key is correct and has necessary permissions |
| Connection timeouts | Network issues, incorrect base URL | Check network connectivity, verify base URL follows the correct format |
| Model not found | Incorrect model name | Verify the model name is correct and available for your account |
| Response too large | Max tokens set too high | Reduce max_tokens parameter to a value supported by the model |
| Base URL formatting | Incorrect URL structure | Check provider documentation for correct URL format, the system will attempt to fix common issues |

For URL formatting issues, the system has automatic URL correction:
- If URL ends with `#`, the system will use the exact URL (minus the #)
- Otherwise, it checks if the URL needs `/v1` appended automatically

Sources: [llm_adapters.py:14-31](), [embedding_adapters.py:9-20]()

## Configuration Best Practices

1. **API Security**: Never share your API keys or include them in code repositories
2. **Model Selection**: Choose appropriate models based on your needs:
   - For high-quality generation: Use advanced models like GPT-4o or DeepSeek
   - For faster, economical generation: Use smaller models like GPT-3.5 or local Ollama models
3. **Performance Tuning**:
   - Adjust temperature based on creativity needs (lower for factual, higher for creative)
   - Set max_tokens appropriate to your chapter size requirements
   - Adjust timeout based on model response time expectations
4. **Testing**: Always test your configuration before starting a full novel generation
5. **Local vs. Cloud**:
   - Local models (Ollama, ML Studio): Lower cost, no API keys, but limited capabilities
   - Cloud services: More powerful, but require API keys and have usage costs

Sources: [ui/config_tab.py:60-227](), [tooltips.py:5-37]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitattributes
- .github/CONTRIBUTING.md
- .github/ISSUE_TEMPLATE/code_issue.yml
- .github/ISSUE_TEMPLATE/opinion.yml
- LICENSE
- main.spec
- requirements.txt
- tooltips.py

</details>



This page provides comprehensive guidance for developers who want to set up their development environment, understand the codebase structure, and contribute to the AI Novel Generator project. For information about using the system as an end-user, see [Configuration](#6).

## Development Environment Setup

Setting up the development environment for AI Novel Generator requires installing Python and several dependencies for natural language processing, LLM integration, vector storage, and UI components.

### Prerequisites

- Python 3.8+
- Git
- A text editor or IDE (VSCode recommended)

### Installation Steps

1. Clone the repository:
   ```bash
   git clone https://github.com/YILING0013/AI_NovelGenerator.git
   cd AI_NovelGenerator
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   # On Windows
   .venv\Scripts\activate
   # On macOS/Linux
   source .venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Dependencies Overview

The project requires several categories of dependencies:

| Category | Key Dependencies |
|----------|-----------------|
| Foundation | typing-extensions, setuptools, wheel |
| NLP | nltk, sentence-transformers, keybert |
| UI | customtkinter |
| Vector DB | chromadb |
| LangChain | langchain, langchain-core, langchain-openai, langchain-community |
| AI Models | openai, google-generativeai, azure-ai-inference |

Sources: [requirements.txt:1-71](), [main.spec:6-21]()

## Project Structure and Architecture

The AI Novel Generator uses a modular architecture with several distinct components that work together to generate novels.

### Development Architecture

```mermaid
flowchart TD
    subgraph "Development Components"
        DevEnv["Development Environment"]
        Testing["Testing Framework"]
        Building["Build System"]
        Packaging["Packaging"]
    end

    subgraph "Core System"
        NovelGen["Novel Generator Core"]
        LLMAdapt["LLM Adapters"]
        EmbedAdapt["Embedding Adapters"]
        VectorDB["Vector Database"]
        UI["User Interface"]
    end

    subgraph "Contribution Workflow"
        Issues["Issue Tracking"]
        PRs["Pull Requests"]
        CodeReview["Code Review"]
    end

    DevEnv --> NovelGen
    DevEnv --> LLMAdapt
    DevEnv --> EmbedAdapt
    DevEnv --> UI
    
    Building --> Packaging
    Packaging -- "PyInstaller" --> main.spec
    
    Issues --> PRs
    PRs --> CodeReview
    
    Testing -- "Validates" --> NovelGen
    Testing -- "Validates" --> LLMAdapt
    Testing -- "Validates" --> EmbedAdapt
    Testing -- "Validates" --> UI
```

Sources: [main.spec:1-72]()

### Extension Points

The system is designed to be extensible, particularly in the following areas:

```mermaid
classDiagram
    class BaseLLMAdapter {
        <<abstract>>
        +invoke(prompt: str) str
    }
    
    class BaseEmbeddingAdapter {
        <<abstract>>
        +embed_documents(texts: List[str]) List[List[float]]
        +embed_query(query: str) List[float]
    }
    
    class LLMFactory {
        +create_llm_adapter(interface_format, params) BaseLLMAdapter
    }
    
    class EmbeddingFactory {
        +create_embedding_adapter(interface_format, params) BaseEmbeddingAdapter
    }
    
    BaseLLMAdapter <|-- OpenAIAdapter
    BaseLLMAdapter <|-- GeminiAdapter
    BaseLLMAdapter <|-- OllamaAdapter
    BaseLLMAdapter <|-- CustomAdapter
    
    BaseEmbeddingAdapter <|-- OpenAIEmbeddingAdapter
    BaseEmbeddingAdapter <|-- OllamaEmbeddingAdapter
    BaseEmbeddingAdapter <|-- CustomEmbeddingAdapter
    
    LLMFactory --> BaseLLMAdapter: creates
    EmbeddingFactory --> BaseEmbeddingAdapter: creates
    
    note for CustomAdapter "Extension Point for New LLMs"
    note for CustomEmbeddingAdapter "Extension Point for New Embeddings"
```

Sources: Based on high-level system architecture diagrams

## Contribution Guidelines

The AI Novel Generator is an open-source project that welcomes contributions. The project follows specific guidelines for submitting issues and pull requests.

### Issue Reporting

There are two primary templates for creating issues:

1. **Code Issues**: For reporting bugs, runtime errors, or logical defects in the code.
   - Use the code issue template for compiler errors, runtime exceptions, or logical flaws.
   - Include reproduction steps, environment information, and relevant logs.

2. **Opinions/Enhancements**: For suggesting new features, optimizations, or improvements.
   - Use the opinion template for feature requests, refactoring suggestions, or performance enhancements.
   - Clearly explain why the feature is needed and provide references if available.

```mermaid
flowchart TD
    Issue["Need to Report Issue"]
    
    subgraph "Issue Type Decision"
        CodeIssue["Code Bug/Error?"]
        Enhancement["Feature/Enhancement?"]
    end
    
    subgraph "Code Issue Process"
        DescribeBug["Describe Bug"]
        ReproSteps["Reproduction Steps"]
        EnvInfo["Environment Info"]
        Logs["Error Logs"]
    end
    
    subgraph "Enhancement Process"
        DescribeFeature["Describe Feature"]
        JustifyNeed["Justify Need"]
        References["Add References"]
    end
    
    Issue --> CodeIssue
    Issue --> Enhancement
    
    CodeIssue -- "Yes" --> DescribeBug
    DescribeBug --> ReproSteps
    ReproSteps --> EnvInfo
    EnvInfo --> Logs
    
    Enhancement -- "Yes" --> DescribeFeature
    DescribeFeature --> JustifyNeed
    JustifyNeed --> References
```

Sources: [.github/CONTRIBUTING.md:7-21](), [.github/ISSUE_TEMPLATE/code_issue.yml:1-61](), [.github/ISSUE_TEMPLATE/opinion.yml:1-49]()

### Pull Request Process

When contributing code to the project, follow these steps:

1. **Fork the Repository**: Create your own fork to make your changes.
2. **Follow Code Style**: Maintain consistent coding style with the rest of the project.
3. **Update Documentation**: If your changes affect functionality, update relevant documentation.
4. **Describe Changes**: Provide a clear description of what your PR addresses.

All code contributions should adhere to the project's license (GNU Affero General Public License v3).

Sources: [.github/CONTRIBUTING.md:40-54](), [LICENSE:1-662]()

## Building and Packaging

The project uses PyInstaller to create standalone executables for distribution.

### Build Configuration

The main build configuration is defined in `main.spec`, which specifies:

- Hidden imports for dependencies
- Data files to include
- Binary dependencies
- Output executable name and properties

To build the application:

```bash
pyinstaller main.spec
```

This will create a distributable package in the `dist` directory that includes all necessary dependencies.

### Key Build Parameters

| Parameter | Purpose |
|-----------|---------|
| hiddenimports | Required Python modules that PyInstaller can't detect automatically |
| datas | Additional non-Python files to include |
| name | Output executable name (includes version number) |
| debug | Whether to include debug information |
| icon | Application icon file |

Sources: [main.spec:1-72]()

## Extending the System

The AI Novel Generator is designed to be extensible, particularly in its integration with different LLM and embedding models.

### Adding New LLM Adapters

To add support for a new language model:

1. Create a new adapter class that inherits from `BaseLLMAdapter`
2. Implement the required methods, especially `invoke()`
3. Register the adapter with the `LLMFactory`

### Adding New Embedding Adapters

Similarly, to add support for a new embedding model:

1. Create a new adapter class that inherits from `BaseEmbeddingAdapter`
2. Implement `embed_documents()` and `embed_query()` methods
3. Register the adapter with the `EmbeddingFactory`

### User Interface Enhancements

If modifying the UI, be aware of the tooltip system which provides guidance text for users. The tooltips are defined in `tooltips.py`.

Example tooltip format:
```python
"component_id": "Tooltip text explaining the component's purpose and usage."
```

Sources: [tooltips.py:1-37]()

## Development Best Practices

When developing for the AI Novel Generator, consider these best practices:

1. **Modular Design**: Keep components loosely coupled to maintain the system's extensibility.
2. **Error Handling**: Implement proper error handling, especially for LLM API calls which may fail.
3. **State Management**: Be careful with state management in the generation process to maintain consistency.
4. **Prompt Engineering**: When modifying prompt templates, test thoroughly to ensure they produce appropriate results.
5. **Resource Efficiency**: Pay attention to token usage and embedding storage efficiency.

## Troubleshooting Common Development Issues

| Issue | Possible Solution |
|-------|------------------|
| Dependencies not found | Ensure your virtual environment is activated and all dependencies are installed |
| UI not displaying correctly | Check CustomTkinter installation and version compatibility |
| LLM API errors | Verify API keys and network connectivity; check rate limits |
| Vector database issues | Check ChromaDB installation and permissions for the storage directory |
| Build errors | Ensure all hidden dependencies are included in the main.spec file |