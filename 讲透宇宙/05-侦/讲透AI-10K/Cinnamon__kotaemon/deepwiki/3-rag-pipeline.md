<!-- source: DeepWiki mcp.deepwiki.com · repo Cinnamon/kotaemon · page 3 RAG Pipeline · fetched 2026-11-19 -->

# RAG Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/ktem/ktem/app.py](libs/ktem/ktem/app.py)
- [libs/ktem/ktem/assets/css/main.css](libs/ktem/ktem/assets/css/main.css)
- [libs/ktem/ktem/assets/js/main.js](libs/ktem/ktem/assets/js/main.js)
- [libs/ktem/ktem/index/base.py](libs/ktem/ktem/index/base.py)
- [libs/ktem/ktem/index/file/base.py](libs/ktem/ktem/index/file/base.py)
- [libs/ktem/ktem/index/file/index.py](libs/ktem/ktem/index/file/index.py)
- [libs/ktem/ktem/index/file/pipelines.py](libs/ktem/ktem/index/file/pipelines.py)
- [libs/ktem/ktem/index/file/ui.py](libs/ktem/ktem/index/file/ui.py)
- [libs/ktem/ktem/pages/chat/__init__.py](libs/ktem/ktem/pages/chat/__init__.py)
- [libs/ktem/ktem/pages/chat/chat_panel.py](libs/ktem/ktem/pages/chat/chat_panel.py)
- [libs/ktem/ktem/pages/chat/control.py](libs/ktem/ktem/pages/chat/control.py)
- [libs/ktem/ktem/reasoning/simple.py](libs/ktem/ktem/reasoning/simple.py)
- [libs/ktem/requirements.txt](libs/ktem/requirements.txt)
- [scripts/migrate/migrate_chroma_db.py](scripts/migrate/migrate_chroma_db.py)

</details>



This document covers the Retrieval-Augmented Generation (RAG) pipeline implementation in kotaemon, including document processing, indexing, retrieval, and answer generation components. The RAG pipeline enables the system to answer questions by retrieving relevant document chunks and using them as context for language model generation.

For information about the chat user interface that invokes the RAG pipeline, see [Chat Interface](#4.1). For details about document processing and indexing strategies, see [Document Processing & Indexing](#3.1). For GraphRAG-specific implementations, see [GraphRAG Implementation](#3.3).

## Pipeline Architecture Overview

The RAG pipeline in kotaemon follows a modular architecture centered around the `FullQAPipeline` class, which orchestrates the entire question-answering process from document retrieval to answer generation.

### Core RAG Flow

```mermaid
graph TB
    User["User Question"] --> ChatPage["ChatPage.chat_fn()"]
    ChatPage --> Pipeline["FullQAPipeline.stream()"]
    
    Pipeline --> QueryProcessing["AddQueryContextPipeline"]
    QueryProcessing --> Retrieval["DocumentRetrievalPipeline.run()"]
    
    Retrieval --> VectorStore["BaseVectorStore"]
    Retrieval --> DocStore["BaseDocumentStore"]
    
    VectorStore --> Evidence["PrepareEvidencePipeline"]
    DocStore --> Evidence
    
    Evidence --> Answering["AnswerWithContextPipeline"]
    Answering --> LLM["ChatLLM"]
    
    LLM --> Citations["prepare_citations()"]
    Citations --> Response["Streamed Response"]
```

**RAG Pipeline Core Components Flow**

The pipeline processes user questions through retrieval, evidence preparation, and answer generation stages, with each component handling specific aspects of the RAG workflow.

Sources: [libs/ktem/ktem/reasoning/simple.py:86-331](), [libs/ktem/ktem/pages/chat/__init__.py:424-547]()

### Main Pipeline Classes

```mermaid
classDiagram
    class FullQAPipeline {
        +retrievers: list[BaseComponent]
        +evidence_pipeline: PrepareEvidencePipeline
        +answering_pipeline: AnswerWithContextPipeline
        +add_query_context: AddQueryContextPipeline
        +stream(message, conv_id, history)
        +retrieve(message, history)
        +show_citations_and_addons()
    }
    
    class DocumentRetrievalPipeline {
        +embedding: BaseEmbeddings
        +rerankers: Sequence[BaseReranking]
        +vector_retrieval: VectorRetrieval
        +top_k: int
        +retrieval_mode: str
        +run(text, doc_ids)
        +generate_relevant_scores()
    }
    
    class IndexPipeline {
        +loader: BaseReader
        +splitter: BaseSplitter
        +vector_indexing: VectorIndexing
        +handle_docs(docs, file_id, file_name)
        +stream(file_path, reindex)
    }
    
    class ChatPage {
        +chat_fn()
        +submit_msg()
        +reasoning_type: Dropdown
        +model_type: Dropdown
    }
    
    FullQAPipeline --> DocumentRetrievalPipeline : uses
    DocumentRetrievalPipeline --> IndexPipeline : retrieves from
    ChatPage --> FullQAPipeline : invokes
```

**Core RAG Pipeline Class Relationships**

The class hierarchy shows how the chat interface invokes reasoning pipelines, which use retrieval components that access indexed documents.

Sources: [libs/ktem/ktem/reasoning/simple.py:86-473](), [libs/ktem/ktem/index/file/pipelines.py:80-326](), [libs/ktem/ktem/pages/chat/__init__.py:200-978]()

## Document Retrieval Process

The retrieval process is handled primarily by the `DocumentRetrievalPipeline` class, which implements hybrid search combining vector similarity and text-based retrieval.

### Retrieval Pipeline Components

| Component | Class | Purpose |
|-----------|-------|---------|
| Vector Retrieval | `VectorRetrieval` | Semantic similarity search using embeddings |
| Text Retrieval | Built into retrieval_mode | Keyword-based search |
| Reranking | `BaseReranking` | Re-score and filter retrieved documents |
| LLM Scoring | `LLMTrulensScoring` | Generate relevance scores using LLM |

The retrieval process supports multiple modes configured via the `retrieval_mode` parameter: `"vector"`, `"text"`, or `"hybrid"`.

```mermaid
sequenceDiagram
    participant QA as "FullQAPipeline"
    participant DR as "DocumentRetrievalPipeline"
    participant VR as "VectorRetrieval"
    participant VS as "VectorStore"
    participant DS as "DocStore"
    participant RR as "Rerankers"
    
    QA->>DR: run(text="user question", doc_ids=selected_files)
    DR->>DR: filter doc_ids to chunk_ids via SQL
    DR->>VR: retrieve with filters and scope
    VR->>VS: query embeddings
    VR->>DS: get document text
    VR->>RR: rerank documents
    RR-->>DR: scored documents
    DR-->>QA: list[RetrievedDocument]
```

**Document Retrieval Sequence**

The retrieval pipeline filters documents by selected files, performs vector/text search, and applies reranking to return the most relevant chunks.

Sources: [libs/ktem/ktem/index/file/pipelines.py:80-222](), [libs/ktem/ktem/reasoning/simple.py:108-164]()

### Retrieval Configuration

The `DocumentRetrievalPipeline.get_user_settings()` method defines configurable parameters:

- `num_retrieval`: Number of chunks to retrieve (default: 10)
- `retrieval_mode`: Search strategy - "vector", "text", or "hybrid"
- `prioritize_table`: Include table context from surrounding pages
- `mmr`: Use Maximum Marginal Relevance for diversity
- `use_reranking`: Enable document reranking
- `use_llm_reranking`: Enable LLM-based relevance scoring

Sources: [libs/ktem/ktem/index/file/pipelines.py:224-278]()

## Answer Generation Pipeline

The answer generation process is handled by the `AnswerWithContextPipeline`, which takes retrieved documents and generates responses using language models.

### Evidence Preparation

```mermaid
graph LR
    Docs["Retrieved Documents"] --> Evidence["PrepareEvidencePipeline"]
    Evidence --> TextEvidence["evidence_mode, evidence, images"]
    
    TextEvidence --> Template["QA Template"]
    Template --> LLM["ChatLLM"]
    
    LLM --> Stream["Streamed Response"]
    Stream --> Citations["Citation Processing"]
    Citations --> Final["Final Answer with Citations"]
```

**Evidence Processing and Answer Generation**

Retrieved documents are processed into evidence context, combined with the question in a template, and fed to the language model for answer generation.

The `PrepareEvidencePipeline` converts `RetrievedDocument` objects into structured evidence that includes:
- Text content organized by document chunks
- Image content for multimodal processing  
- Metadata for citation generation

Sources: [libs/ktem/ktem/reasoning/simple.py:295-296](), [libs/kotaemon/kotaemon/indices/qa/format_context.py]()

### Language Model Integration

The pipeline supports multiple language models through the `ChatLLM` interface:

```python
# From FullQAPipeline.get_pipeline()
llm = llms.get(llm_name, llms.get_default())
answer_pipeline.llm = llm
answer_pipeline.citation_pipeline.llm = llm
```

Key configuration parameters:
- `system_prompt`: System instructions for the LLM
- `qa_template`: Template combining question and evidence context
- `enable_citation`: Whether to generate citations
- `enable_mindmap`: Whether to create mindmap outputs
- `lang`: Response language setting

Sources: [libs/ktem/ktem/reasoning/simple.py:341-395]()

## Chat Interface Integration

The RAG pipeline integrates with the chat interface through the `ChatPage` class, which manages conversation flow and invokes reasoning pipelines.

### Chat Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as "ChatPage"
    participant Control as "ConversationControl"
    participant Pipeline as "FullQAPipeline"
    participant DB as "Database"
    
    User->>UI: submit_msg(chat_input)
    UI->>UI: extract file references (@filename)
    UI->>UI: extract URLs
    UI->>Control: create/select conversation
    Control->>DB: persist conversation
    UI->>Pipeline: stream(message, conv_id, history)
    Pipeline-->>UI: yield Document chunks
    UI->>UI: update chat interface
    UI->>DB: persist_data_source()
```

**Chat Interface RAG Integration**

The chat interface handles message submission, file selection, conversation management, and streams responses from the RAG pipeline back to the user.

### Message Processing Features

The chat interface supports several input processing features:

1. **File References**: Users can reference files using `@filename` syntax
2. **URL Processing**: Automatic URL detection and indexing
3. **Web Search**: Special `@web_search` command integration
4. **Multimodal Input**: File uploads and images in chat

The `submit_msg()` method processes these inputs using regex patterns and updates the file selector state accordingly.

Sources: [libs/ktem/ktem/pages/chat/__init__.py:873-978](), [libs/ktem/ktem/utils/__init__.py:29]()

### Settings and Configuration

The chat interface provides runtime configuration through UI components:

| Setting | Component | Purpose |
|---------|-----------|---------|
| Reasoning Type | `reasoning_type` dropdown | Select reasoning pipeline |
| Model Selection | `model_type` dropdown | Choose language model |
| Language | `language` dropdown | Set response language |
| Citation Style | `citation` dropdown | Configure citation format |
| Mindmap Generation | `use_mindmap` checkbox | Enable mindmap creation |

These settings are passed to the `FullQAPipeline.get_pipeline()` method to configure the reasoning pipeline at runtime.

Sources: [libs/ktem/ktem/pages/chat/__init__.py:342-387](), [libs/ktem/ktem/reasoning/simple.py:341-395]()

## Pipeline Extensibility

The RAG pipeline architecture supports extensibility through base classes and configuration systems:

### Custom Reasoning Pipelines

New reasoning pipelines can be implemented by extending `BaseReasoning` and implementing required methods:

- `stream()`: Main processing method that yields response chunks
- `get_pipeline()`: Factory method for pipeline configuration  
- `get_user_settings()`: Define configurable parameters
- `get_info()`: Provide pipeline metadata

### Retriever Pipeline Customization

Custom retrievers extend `BaseFileIndexRetriever` and define:

- `run()`: Core retrieval logic
- `get_pipeline()`: Configuration factory
- `get_user_settings()`: Retrieval parameters

The system supports multiple retriever pipelines per index, configured through `FILE_INDEX_RETRIEVER_PIPELINES` settings.

Sources: [libs/ktem/ktem/reasoning/base.py](), [libs/ktem/ktem/index/file/base.py:7-35](), [libs/ktem/ktem/index/file/index.py:199-237]()

---

