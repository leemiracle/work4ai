<!-- source: DeepWiki mcp.deepwiki.com · repo YILING0013/AI_NovelGenerator · page 1 Overview · fetched 2026-11-12 -->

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

