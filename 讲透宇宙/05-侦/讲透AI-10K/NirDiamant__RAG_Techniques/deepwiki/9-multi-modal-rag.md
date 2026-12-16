<!-- source: DeepWiki mcp.deepwiki.com · repo NirDiamant/RAG_Techniques · page 9 Multi-Modal RAG · fetched 2026-11-19 -->

# Multi-Modal RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/subscribe-button.svg](images/subscribe-button.svg)

</details>



Multi-Modal RAG extends traditional Retrieval-Augmented Generation systems to handle diverse data types including text, images, and multimedia content. This approach enables querying and content generation from complex documents containing both textual and visual information.

For information about traditional text-only RAG approaches, see [Foundational RAG Techniques](#2). For graph-based approaches to multi-modal data, see [Graph-Based RAG Architectures](#6).

## Purpose and Scope

Multi-Modal RAG systems process documents containing multiple content types (text, images, tables, diagrams) and enable natural language queries that can retrieve and reason over both textual and visual elements. The implementation demonstrates indexing PDF documents while preserving visual content and enabling cross-modal retrieval.

## System Architecture

The multi-modal RAG system consists of several key components that work together to process, index, and retrieve multi-modal content:

```mermaid
flowchart TD
    PDF["PDF Document"]
    COLPALI["RAGMultiModalModel (ColPali v1.2)"]
    INDEX["Document Index (Text + Images)"]
    QUERY["Natural Language Query"]
    SEARCH["Search Results"]
    B64["Base64 Image Data"]
    GEMINI["Gemini Model"]
    RESPONSE["Generated Response"]
    
    PDF --> COLPALI
    COLPALI --> INDEX
    QUERY --> SEARCH
    INDEX --> SEARCH
    SEARCH --> B64
    B64 --> GEMINI
    QUERY --> GEMINI
    GEMINI --> RESPONSE
```

**Multi-Modal RAG System Architecture**

Sources: [all_rag_techniques/multi_model_rag_with_colpali.ipynb:17-22]()

## Key Components

### RAGMultiModalModel

The `RAGMultiModalModel` class from the `byaldi` library serves as the core indexing and retrieval engine. It utilizes the ColPali model for processing multi-modal documents:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Model Loading | Initialize pre-trained ColPali model | `RAGMultiModalModel.from_pretrained("vidore/colpali-v1.2")` |
| Document Indexing | Process and store text + image content | `.index()` method with PDF input |
| Similarity Search | Retrieve relevant segments | `.search()` method with query string |

### Image Processing Pipeline

Multi-modal retrieval requires specialized handling of visual content through base64 encoding and decoding:

```mermaid
flowchart LR
    PDF_PAGE["PDF Page"]
    EXTRACT["Image Extraction"]
    B64_ENCODE["Base64 Encoding"]
    STORAGE["Index Storage"]
    RETRIEVAL["Search Retrieval"]
    B64_DECODE["Base64 Decoding"]
    IMAGE_DATA["Image Data"]
    
    PDF_PAGE --> EXTRACT
    EXTRACT --> B64_ENCODE
    B64_ENCODE --> STORAGE
    STORAGE --> RETRIEVAL
    RETRIEVAL --> B64_DECODE
    B64_DECODE --> IMAGE_DATA
```

**Image Processing and Storage Flow**

Sources: [all_rag_techniques/multi_model_rag_with_colpali.ipynb:21-22](), [all_rag_techniques/multi_model_rag_with_colpali.ipynb:454-467]()

### Content Generation Integration

The system integrates with language models (Gemini) to generate responses based on both retrieved text and visual content:

```mermaid
flowchart TD
    QUERY_INPUT["User Query"]
    SEARCH_RESULTS["Retrieved Results"]
    IMAGE_DECODE["base64.b64decode()"]
    DECODED_IMAGES["Decoded Images"]
    GEMINI_MODEL["Gemini Model"]
    FINAL_RESPONSE["Generated Answer"]
    
    QUERY_INPUT --> SEARCH_RESULTS
    SEARCH_RESULTS --> IMAGE_DECODE
    IMAGE_DECODE --> DECODED_IMAGES
    QUERY_INPUT --> GEMINI_MODEL
    DECODED_IMAGES --> GEMINI_MODEL
    GEMINI_MODEL --> FINAL_RESPONSE
```

**Content Generation with Multi-Modal Context**

Sources: [all_rag_techniques/multi_model_rag_with_colpali.ipynb:18-21](), [all_rag_techniques/multi_model_rag_with_colpali.ipynb:454]()

## Implementation Details

### Document Indexing Process

The indexing process splits documents into both text and image segments, storing them in a searchable format:

```python
# Model initialization
RAG = RAGMultiModalModel.from_pretrained("vidore/colpali-v1.2", verbose=1)

# Document indexing with image storage
RAG.index(
    input_path="./docs/attention_is_all_you_need.pdf",
    index_name="attention_is_all_you_need", 
    store_collection_with_index=True,
    overwrite=True
)
```

**Key indexing parameters:**
- `input_path`: Source document location
- `index_name`: Identifier for the created index
- `store_collection_with_index`: Enables base64 image storage
- `overwrite`: Replaces existing indices

Sources: [all_rag_techniques/multi_model_rag_with_colpali.ipynb:398-403]()

### Query and Retrieval

Natural language queries retrieve relevant document segments containing both text and visual elements:

```python
# Execute search query
query = "What is the BLEU score of the Transformer (base model)?"
results = RAG.search(query, k=1)

# Process retrieved image data
image_bytes = base64.b64decode(results[0].base64)
```

Sources: [all_rag_techniques/multi_model_rag_with_colpali.ipynb:423](), [all_rag_techniques/multi_model_rag_with_colpali.ipynb:434](), [all_rag_techniques/multi_model_rag_with_colpali.ipynb:454]()

## Data Flow Architecture

The complete data flow demonstrates how multi-modal content moves through the system:

```mermaid
sequenceDiagram
    participant USER as "User"
    participant RAG as "RAGMultiModalModel"
    participant INDEX as "Document Index"
    participant GEMINI as "Gemini Model"
    
    Note over USER,GEMINI: Indexing Phase
    USER->>RAG: PDF Document
    RAG->>INDEX: Store text + base64 images
    INDEX-->>RAG: Indexing complete
    
    Note over USER,GEMINI: Query Phase  
    USER->>RAG: Natural language query
    RAG->>INDEX: Similarity search
    INDEX-->>RAG: Retrieved segments + images
    RAG->>RAG: base64.b64decode(results.base64)
    RAG->>GEMINI: Query + decoded images
    GEMINI-->>USER: Generated response
```

**Multi-Modal RAG Query Processing Sequence**

Sources: [all_rag_techniques/multi_model_rag_with_colpali.ipynb:29-45]()

## Benefits and Applications

### Multi-Modal Support
- **Text and Images**: Processes both textual content and visual elements
- **Unified Retrieval**: Single query interface for cross-modal search
- **Context Preservation**: Maintains relationships between text and associated images

### Streamlined Pipeline
- **Integrated Processing**: End-to-end pipeline from indexing to generation
- **Base64 Management**: Efficient image storage and retrieval mechanism
- **LLM Integration**: Seamless connection with advanced language models

### Use Cases
- **Research Papers**: Query scientific documents with figures and diagrams
- **Technical Manuals**: Search documentation containing screenshots and illustrations  
- **Educational Content**: Retrieve lessons with associated visual materials

Sources: [all_rag_techniques/multi_model_rag_with_colpali.ipynb:34-37]()

## Technical Dependencies

| Dependency | Purpose | Installation |
|------------|---------|--------------|
| `byaldi` | Core RAG multi-modal functionality | `pip install byaldi` |
| `base64` | Image encoding/decoding | Built-in Python module |
| `pillow` | Image processing utilities | `pip install pillow` |
| `transformers` | Hugging Face model support | `pip install transformers` |

The system requires a Hugging Face API token (`HF_token`) for accessing the ColPali model from the `vidore/colpali-v1.2` repository.

Sources: [all_rag_techniques/multi_model_rag_with_colpali.ipynb:69-70](), [all_rag_techniques/multi_model_rag_with_colpali.ipynb:85](), [all_rag_techniques/multi_model_rag_with_colpali.ipynb:123](), [all_rag_techniques/multi_model_rag_with_colpali.ipynb:136]()

---

