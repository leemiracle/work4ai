<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/WebGLM · extra page Filtering · fetched 2026-11-19 -->

# Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/retriever/filtering/contriver.py](model/retriever/filtering/contriver.py)

</details>



This document describes the reference filtering functionality within the WebGLM retrieval system. The filtering component is responsible for selecting the most relevant web content based on the user's query, ensuring that only the most pertinent information is passed to the generator component. For information about the extraction of content from web pages, see [Extracting](#2.1.3).

## Overview

The filtering subsystem represents the final stage in the retrieval pipeline. After web content has been searched, fetched, and extracted, the filtering component evaluates the relevance of each text fragment to the original query and selects only the most relevant pieces. This process is crucial for:

1. Reducing noise in the retrieved information
2. Ensuring the generator component has high-quality, relevant context
3. Fitting the most important information within model context limits

```mermaid
flowchart LR
    Query["User Query"] --> Searcher["Searcher"]
    Searcher --> |URLs| Fetcher["Fetcher"]
    Fetcher --> |HTML Content| Extractor["Extractor"]
    Extractor --> |Text Paragraphs| Filter["ReferenceFilter"]
    Filter --> |Top K References| FinalReferences["Filtered References"]
    
    ContrieverScorer["ContrieverScorer"] --> |Provides Scoring| Filter
```

Sources: [model/retriever/filtering/contriver.py]()

## Filtering Architecture

The filtering component is implemented through two main classes:

1. `ContrieverScorer`: A utility class that performs the core embedding and scoring functionality
2. `ReferenceFilter`: The main interface that processes paragraph collections and returns the most relevant ones

```mermaid
classDiagram
    class ContrieverScorer {
        -tokenizer
        -query_encoder
        -reference_encoder
        -device
        -max_batch_size
        +get_query_embeddings(sentences)
        +get_embeddings(sentences)
        +score_documents_on_query(query, documents)
        +select_topk(query, documents, k)
    }
    
    class ReferenceFilter {
        -scorer: ContrieverScorer
        +produce_references(query, paragraphs, topk)
    }
    
    ReferenceFilter --> ContrieverScorer : uses
```

Sources: [model/retriever/filtering/contriver.py:7-86]()

## ContrieverScorer

The `ContrieverScorer` class provides the core functionality for calculating relevance between a query and potential reference documents. It uses a dual-encoder architecture based on the Contriever model to create separate embeddings for queries and documents, then calculates similarity scores.

### Initialization and Setup

The `ContrieverScorer` initializes with pre-trained query and reference encoders, which are loaded from a checkpoint path:

```mermaid
flowchart TD
    Init["ContrieverScorer Initialization"] --> LoadTokenizer["Load Contriever Tokenizer"]
    Init --> LoadQueryEncoder["Load Query Encoder from Checkpoint"]
    Init --> LoadRefEncoder["Load Reference Encoder from Checkpoint"]
    LoadTokenizer & LoadQueryEncoder & LoadRefEncoder --> MoveToDevice["Move Models to Device"]
```

Sources: [model/retriever/filtering/contriver.py:8-19]()

### Embedding and Scoring Process

The scoring process involves:

1. Converting the query text into dense vector embeddings
2. Converting document texts into dense vector embeddings
3. Calculating similarity scores using dot product between query and document embeddings
4. Selecting the top-k documents based on these scores

```mermaid
flowchart LR
    Query["Query Text"] --> QueryEnc["Query Encoder"]
    QueryEnc --> QueryEmb["Query Embedding"]
    
    Docs["Document Texts"] --> RefEnc["Reference Encoder"]
    RefEnc --> DocEmbs["Document Embeddings"]
    
    QueryEmb & DocEmbs --> DotProduct["Dot Product Similarity"]
    DotProduct --> TopK["Select Top-K Documents"]
```

Sources: [model/retriever/filtering/contriver.py:21-71]()

## ReferenceFilter

The `ReferenceFilter` class serves as the main interface for the filtering functionality. It accepts a list of candidate paragraphs (typically extracted from web content) and returns the most relevant ones for a given query.

### Initialization

The `ReferenceFilter` is initialized with a checkpoint path that is passed to the internal `ContrieverScorer`:

```python
filter = ReferenceFilter(retriever_ckpt_path, device, max_batch_size)
```

Sources: [model/retriever/filtering/contriver.py:74-76]()

### Reference Selection Process

The reference selection process is implemented in the `produce_references` method:

```mermaid
sequenceDiagram
    participant Client
    participant ReferenceFilter
    participant ContrieverScorer
    
    Client->>ReferenceFilter: produce_references(query, paragraphs, topk)
    ReferenceFilter->>ReferenceFilter: Extract texts from paragraphs
    ReferenceFilter->>ContrieverScorer: select_topk(query, texts, topk)
    ContrieverScorer->>ContrieverScorer: get_query_embeddings([query])
    ContrieverScorer->>ContrieverScorer: get_embeddings(texts)
    ContrieverScorer->>ContrieverScorer: Calculate similarity scores
    ContrieverScorer-->>ReferenceFilter: Return top-k indices
    ReferenceFilter->>ReferenceFilter: Select paragraphs by indices
    ReferenceFilter-->>Client: Return selected paragraphs
```

Sources: [model/retriever/filtering/contriver.py:78-84]()

## Technical Details

### Embedding Calculation

Both query and document embeddings are calculated using the same approach:

1. Tokenize the input text
2. Pass tokens through the respective encoder (query or reference)
3. Apply mean pooling to get a single embedding vector per text:
   - Mask padded tokens
   - Sum token embeddings
   - Divide by the number of actual tokens

This produces fixed-size dense vectors that represent the semantic content of the input text.

Sources: [model/retriever/filtering/contriver.py:21-55]()

### Batch Processing

To handle large numbers of documents efficiently, the `select_topk` method processes documents in batches:

```mermaid
flowchart TB
    Start["Start select_topk"] --> Split["Split documents into batches"]
    Split --> Process["Process each batch"]
    Process --> Concat["Concatenate all scores"]
    Concat --> Return["Return top-k scores and indices"]
    
    subgraph "Batch Processing"
        Process --> |"Batch 1"| Score1["Calculate scores"]
        Process --> |"Batch 2"| Score2["Calculate scores"]
        Process --> |"..."| ScoreN["Calculate scores"]
    end
```

The maximum batch size is configurable and defaults to 400 documents per batch.

Sources: [model/retriever/filtering/contriver.py:62-71]()

## Integration with Retrieval Pipeline

The filtering component operates as the final stage in the retrieval pipeline:

```mermaid
flowchart TB
    Question["User Question"] --> Retriever["ReferenceRetriever"]
    
    subgraph Retriever
        Search["Search for URLs"] --> Fetch["Fetch Content"]
        Fetch --> Extract["Extract Text"]
        Extract --> |"Raw Paragraphs"| Filter["Filter References"]
    end
    
    subgraph "Filtering Process"
        Filter --> |"Paragraphs with metadata"| ReferenceFilter["ReferenceFilter.produce_references()"]
        ReferenceFilter --> ContrieverScorer["ContrieverScorer.select_topk()"]
        ContrieverScorer --> |"Similarity Scores"| TopK["Select Top-K Paragraphs"]
    end
    
    Filter --> |"Filtered References"| Generator["Generator Component"]
```

The filtering process ensures that only the most relevant content is passed to the generator component, improving both the quality and efficiency of the response generation.

Sources: [model/retriever/filtering/contriver.py]()

## Data Structure

The `produce_references` method expects paragraphs in a specific format and returns the filtered paragraphs in the same format:

| Field | Type | Description |
|-------|------|-------------|
| title | string | The title of the source document |
| url | string | The URL where the content was found |
| text | string | The actual paragraph text |

The method extracts the text field for scoring but returns the complete paragraph objects for the top-ranking items.

Sources: [model/retriever/filtering/contriver.py:78-84]()

## Summary

The filtering component plays a crucial role in the WebGLM retrieval pipeline by:

1. Utilizing dense embeddings to represent both queries and documents
2. Calculating semantic similarity between queries and potential references
3. Selecting only the most relevant references to be used for response generation

This relevance-based filtering ensures that the generator component receives high-quality context, leading to more accurate and factual responses.

---

