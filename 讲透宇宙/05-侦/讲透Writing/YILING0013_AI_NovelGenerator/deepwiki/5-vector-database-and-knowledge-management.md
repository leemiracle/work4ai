<!-- source: DeepWiki mcp.deepwiki.com · repo YILING0013/AI_NovelGenerator · page 5 Vector Database and Knowledge Management · fetched 2026-11-12 -->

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

