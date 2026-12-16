<!-- source: DeepWiki mcp.deepwiki.com · repo YILING0013/AI_NovelGenerator · page 2 System Architecture · fetched 2026-11-12 -->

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

