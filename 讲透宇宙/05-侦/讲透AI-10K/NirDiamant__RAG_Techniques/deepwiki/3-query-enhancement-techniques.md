<!-- source: DeepWiki mcp.deepwiki.com · repo NirDiamant/RAG_Techniques · page 3 Query Enhancement Techniques · fetched 2026-11-19 -->

# Query Enhancement Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/subscribe-button.svg](images/subscribe-button.svg)

</details>



## Purpose and Scope

This document covers techniques that enhance query processing before retrieval in RAG (Retrieval-Augmented Generation) systems. Query enhancement aims to improve the alignment between user queries and the document corpus, addressing the semantic gap that often exists between how users formulate questions and how information is expressed in documents. These techniques can significantly improve retrieval accuracy, leading to better context selection and more accurate final responses.

For techniques focused on enriching document context after retrieval, see [Context Enrichment Techniques](#4).

Sources: [README.md:165-190]()

## Understanding the Query Enhancement Challenge

In traditional RAG systems, user queries are directly embedded and compared against document embeddings in the vector store. However, this direct approach has several limitations:

1. **Query-Document Style Mismatch**: Users often phrase queries as questions, while documents are written as declarative statements
2. **Vocabulary Mismatch**: Different terminology between queries and documents
3. **Brevity of Queries**: User queries are typically much shorter than the documents they aim to retrieve
4. **Contextual Ambiguity**: Lack of context in short queries can lead to ambiguous interpretations

Query enhancement techniques address these challenges by transforming or augmenting the original user query to better align with the document representation.

Sources: [all_rag_techniques/HyPE_Hypothetical_Prompt_Embeddings.ipynb:7-14]()

## Query Enhancement in the RAG Pipeline

Query enhancement fits into the RAG pipeline as a pre-processing step before the actual retrieval operation.

### Traditional RAG vs Query-Enhanced RAG Pipeline

```mermaid
flowchart LR
    subgraph "Indexing Phase"
        docs["PDF Documents"] --> PyPDFLoader["PyPDFLoader"]
        PyPDFLoader --> RecursiveCharacterTextSplitter["RecursiveCharacterTextSplitter"]
        RecursiveCharacterTextSplitter --> chunks["Document Chunks"]
        chunks --> OpenAIEmbeddings["OpenAIEmbeddings"]
        OpenAIEmbeddings --> FAISS["FAISS VectorStore"]
    end
    
    subgraph "Query Enhancement Phase"
        userQuery["User Query"] --> queryTransformation["Query Transformation"]
        queryTransformation --> ChatOpenAI["ChatOpenAI LLM"]
        ChatOpenAI --> enhancedQuery["Enhanced Query"]
        enhancedQuery --> OpenAIEmbeddings2["OpenAIEmbeddings"]
        OpenAIEmbeddings2 --> queryVector["Query Vector"]
    end
    
    subgraph "Retrieval Phase"
        queryVector --> retriever["VectorStoreRetriever"]
        FAISS --> retriever
        retriever --> context["Retrieved Context"]
        context --> generateAnswer["Generate Answer"]
        generateAnswer --> finalAnswer["Final Answer"]
    end
```

Sources: [README.md:172-185](), [all_rag_techniques/HyPE_Hypothetical_Prompt_Embeddings.ipynb:20-50](), [all_rag_techniques_runnable_scripts/HyPE_Hypothetical_Prompt_Embeddings.py:27-47]()

## Query Transformation Techniques

Query transformations involve modifying the original user query to improve retrieval effectiveness through various methods. The repository implements these through the `query_transformations.ipynb` notebook with multiple transformation strategies.

### Query Rewriting

This technique reformulates the original query to better match the document corpus while preserving the original intent. It can expand the query with synonyms, rephrase it for clarity, or add domain-specific terminology.

### Step-back Prompting

Step-back prompting generates broader queries that capture the conceptual understanding of the original query, helping to retrieve more general context before addressing specific details.

### Sub-query Decomposition 

Complex queries are broken down into simpler sub-queries, with each sub-query targeting a specific aspect of the original question. The results from each sub-query are then combined to provide comprehensive context.

### Implementation Architecture

```mermaid
flowchart TD
    originalQuery["Original User Query"] --> queryAnalyzer["Query Analysis Component"]
    queryAnalyzer --> rewriteEngine["Query Rewrite Engine"]
    queryAnalyzer --> stepBackEngine["Step-back Prompt Engine"]
    queryAnalyzer --> decompositionEngine["Sub-query Decomposition Engine"]
    
    rewriteEngine --> rewrittenQuery["Rewritten Query"]
    stepBackEngine --> broadQuery["Broader Context Query"]
    decompositionEngine --> subQuery1["Sub-query 1"]
    decompositionEngine --> subQuery2["Sub-query 2"]
    decompositionEngine --> subQueryN["Sub-query N"]
    
    rewrittenQuery --> retrieval1["Retrieval Process"]
    broadQuery --> retrieval2["Retrieval Process"]
    subQuery1 --> retrieval3["Retrieval Process"]
    subQuery2 --> retrieval4["Retrieval Process"]
    subQueryN --> retrievalN["Retrieval Process"]
    
    retrieval1 --> resultMerger["Result Merger"]
    retrieval2 --> resultMerger
    retrieval3 --> resultMerger
    retrieval4 --> resultMerger
    retrievalN --> resultMerger
    
    resultMerger --> finalContext["Final Context Set"]
```

Sources: [README.md:174-185](), [all_rag_techniques/query_transformations.ipynb]()

## Hypothetical Document Embedding (HyDE)

HyDE addresses the query-document style mismatch by generating hypothetical documents that would answer the query, then using these documents for embedding and retrieval.

### How HyDE Works

1. The system generates a hypothetical document that would answer the user's query
2. This hypothetical document is embedded (not the original query)
3. The embedding is used to retrieve relevant documents from the vector store
4. Retrieved documents provide context for the final answer

```mermaid
flowchart LR
    query["User Query"] --> genHyp["Generate\nHypothetical Answer"]
    genHyp --> hypDoc["Hypothetical\nDocument"]
    hypDoc --> embed["Embed\nHypothetical Doc"]
    embed --> retrieve["Retrieve\nSimilar Documents"]
    retrieve --> context["Context for LLM"]
```

HyDE improves retrieval by bridging the gap between query format and document format - embedding an answer-like text rather than a question-like text.

Sources: [README.md:177-189]()

## Hypothetical Prompt Embedding (HyPE)

HyPE is an advancement over HyDE that moves the hypothetical generation to the indexing phase rather than the query phase, significantly reducing runtime computational overhead.

### How HyPE Works

1. **Indexing Phase**: For each document chunk, HyPE generates multiple hypothetical questions that the chunk would answer
2. **Storage**: Both the chunk and its generated questions are embedded and stored in the vector database
3. **Query Phase**: The user query is directly matched against both stored document embeddings and question embeddings
4. **Retrieval**: The system retrieves documents based on similarity to either their content or their associated questions

```mermaid
flowchart TB
    subgraph "HyPE Indexing Phase"
        docs["Document\nChunks"] --> genQ["Generate\nHypothetical Questions"]
        genQ --> questions["Multiple Questions\nPer Chunk"]
        questions --> embedQ["Embed\nQuestions"]
        embedQ --> store["Vector\nStore"]
    end
    
    subgraph "HyPE Query Phase"
        query["User Query"] --> embedU["Embed\nUser Query"]
        embedU --> match["Match Against\nQuestion Embeddings"]
        store --> match
        match --> chunks["Retrieved\nChunks"]
    end
```

### Key Implementation Components

The HyPE implementation in this repository consists of several critical components that bridge natural language processing with vector storage:

#### HyPE Class Architecture

```mermaid
classDiagram
    class HyPE {
        -FAISS vector_store
        -VectorStoreRetriever chunks_query_retriever
        -dict time_records
        +__init__(path, chunk_size, chunk_overlap, n_retrieved)
        +generate_hypothetical_prompt_embeddings(chunk_text)
        +prepare_vector_store(chunks)
        +encode_pdf(path, chunk_size, chunk_overlap)
        +run(query)
    }
    
    class generate_hypothetical_prompt_embeddings {
        +ChatOpenAI llm
        +OpenAIEmbeddings embedding_model
        +PromptTemplate question_gen_prompt
        +Chain question_chain
        +StrOutputParser parser
    }
    
    class prepare_vector_store {
        +FAISS vector_store
        +ThreadPoolExecutor executor
        +InMemoryDocstore docstore
        +IndexFlatL2 faiss_index
    }
    
    class encode_pdf {
        +PyPDFLoader loader
        +RecursiveCharacterTextSplitter text_splitter
        +replace_t_with_space cleaner
    }
    
    HyPE --> generate_hypothetical_prompt_embeddings
    HyPE --> prepare_vector_store
    HyPE --> encode_pdf
```

#### Core Processing Pipeline

```mermaid
flowchart TD
    pdfPath["PDF File Path"] --> PyPDFLoader["PyPDFLoader.load()"]
    PyPDFLoader --> RecursiveCharacterTextSplitter["RecursiveCharacterTextSplitter\n(chunk_size=1000, overlap=200)"]
    RecursiveCharacterTextSplitter --> cleanedTexts["replace_t_with_space(texts)"]
    
    cleanedTexts --> ThreadPoolExecutor["ThreadPoolExecutor\n(parallel processing)"]
    ThreadPoolExecutor --> generateQuestions["generate_hypothetical_prompt_embeddings()"]
    
    generateQuestions --> ChatOpenAI["ChatOpenAI(temperature=0, model='gpt-4o-mini')"]
    ChatOpenAI --> PromptTemplate["PromptTemplate.from_template()"]
    PromptTemplate --> questionList["List of hypothetical questions"]
    
    questionList --> OpenAIEmbeddings["OpenAIEmbeddings.embed_documents()"]
    OpenAIEmbeddings --> embeddings["Question embeddings"]
    
    embeddings --> FAISS["FAISS.add_embeddings()"]
    FAISS --> VectorStoreRetriever["VectorStoreRetriever(k=3)"]
```

The implementation process involves:

1. **Text Preprocessing**: Documents are loaded using `PyPDFLoader` and split into chunks using `RecursiveCharacterTextSplitter`
2. **Question Generation**: Each chunk is processed by `ChatOpenAI` to generate multiple potential questions via `PromptTemplate`
3. **Embedding Generation**: Questions are embedded using `OpenAIEmbeddings` with the `text-embedding-3-small` model
4. **Vector Store Creation**: Embeddings are stored in a `FAISS` index with `InMemoryDocstore` for efficient similarity search

Sources: [all_rag_techniques/HyPE_Hypothetical_Prompt_Embeddings.ipynb:210-318](), [all_rag_techniques_runnable_scripts/HyPE_Hypothetical_Prompt_Embeddings.py:21-108]()

### Benefits of HyPE over HyDE

HyPE offers several advantages compared to HyDE:

| Feature | HyDE | HyPE |
|---------|------|------|
| Generation Timing | At query time | At indexing time |
| Runtime Overhead | High (LLM call per query) | Low (no LLM calls at query time) |
| Latency | Higher | Lower |
| Retrieval Quality | Good | Better (multiple question representations) |
| Implementation Complexity | Lower | Higher (requires preprocessing) |
| Scalability | Limited by query-time costs | Highly scalable for many queries |

HyPE improves retrieval precision by up to 42 percentage points and claim recall by up to 45 percentage points according to research cited in the implementation.

Sources: [all_rag_techniques/HyPE_Hypothetical_Prompt_Embeddings.ipynb:44-66]()

## Document Augmentation with Question Generation

While distinct from direct query enhancement, document augmentation with question generation shares conceptual similarities. This technique enriches documents at indexing time by generating and storing potential questions alongside document content.

### Implementation Architecture

The document augmentation system uses a two-tier approach with configurable question generation levels:

```mermaid
flowchart TD
    subgraph "Configuration"
        QuestionGeneration["QuestionGeneration Enum"]
        QuestionGeneration --> DOCUMENT_LEVEL["DOCUMENT_LEVEL = 1"]
        QuestionGeneration --> FRAGMENT_LEVEL["FRAGMENT_LEVEL = 2"]
    end
    
    subgraph "Document Processing"
        pdfContent["PDF Content"] --> split_document["split_document()\n(DOCUMENT_MAX_TOKENS=4000)"]
        split_document --> textDocuments["Text Documents"]
        textDocuments --> fragmentSplit["split_document()\n(FRAGMENT_MAX_TOKENS=128)"]
        fragmentSplit --> textFragments["Text Fragments"]
    end
    
    subgraph "Question Generation Engine"
        textFragments --> generate_questions["generate_questions()"]
        generate_questions --> ChatOpenAI["ChatOpenAI(model='gpt-4o-mini')"]
        ChatOpenAI --> PromptTemplate["PromptTemplate + QuestionList"]
        PromptTemplate --> clean_and_filter_questions["clean_and_filter_questions()"]
        clean_and_filter_questions --> questionSet["Filtered Question Set"]
    end
    
    subgraph "Vector Store Creation"
        questionSet --> Document["Document objects"]
        textFragments --> Document
        Document --> OpenAIEmbeddingsWrapper["OpenAIEmbeddingsWrapper"]
        OpenAIEmbeddingsWrapper --> FAISS["FAISS.from_documents()"]
        FAISS --> VectorStoreRetriever["VectorStoreRetriever(k=1)"]
    end
```

### Core Classes and Functions

The implementation uses several key classes that bridge document processing with question generation:

```mermaid
classDiagram
    class QuestionGeneration {
        <<enumeration>>
        DOCUMENT_LEVEL: int = 1
        FRAGMENT_LEVEL: int = 2
    }
    
    class QuestionList {
        +List~str~ question_list
    }
    
    class OpenAIEmbeddingsWrapper {
        +embed_query(query: str): List~float~
        +__call__(query: str): List~float~
    }
    
    class process_documents {
        +split_document(content, chunk_size, overlap)
        +generate_questions(text): List~str~
        +clean_and_filter_questions(questions)
        +FAISS.from_documents()
    }
    
    QuestionGeneration --> process_documents
    QuestionList --> generate_questions
    OpenAIEmbeddingsWrapper --> process_documents
```

### Implementation Details

1. **Document Splitting**: Content is split using `split_document()` with configurable token limits (`DOCUMENT_MAX_TOKENS=4000`, `FRAGMENT_MAX_TOKENS=128`)
2. **Question Generation**: The `generate_questions()` function uses `ChatOpenAI` with structured output via `QuestionList` 
3. **Question Filtering**: `clean_and_filter_questions()` removes numbered prefixes and ensures questions end with '?'
4. **Dual Storage**: Both original fragments and generated questions are stored as `Document` objects with metadata
5. **Flexible Retrieval**: `VectorStoreRetriever` can match against either document content or augmented questions

This approach effectively expands the "surface area" of documents that can be matched by user queries through the dual indexing of content and questions.

Sources: [all_rag_techniques/document_augmentation.ipynb:143-415]()

## Integration Considerations

When implementing query enhancement techniques, consider:

1. **Computational Overhead**: Techniques like HyDE require additional LLM calls during query processing, increasing latency
2. **Storage Requirements**: Techniques like HyPE require more storage space to maintain multiple representations
3. **Query Complexity**: More complex queries may benefit from decomposition, while simpler queries may work well with rewriting
4. **Domain Specificity**: Some domains may benefit from specialized query transformations

The choice of technique should be guided by your specific application requirements, latency constraints, and the nature of your document corpus and expected queries.

## Code Examples

### HyPE Implementation

The core of the HyPE implementation involves generating hypothetical questions through the `generate_hypothetical_prompt_embeddings()` function:

#### Question Generation Process

The `generate_hypothetical_prompt_embeddings()` function in [all_rag_techniques/HyPE_Hypothetical_Prompt_Embeddings.ipynb:215-249]() implements the core logic:

- Uses `ChatOpenAI(temperature=0, model_name="gpt-4o-mini")` for consistent question generation
- Applies `PromptTemplate.from_template()` with specific instructions for question formatting
- Processes responses with `StrOutputParser()` and custom parsing logic
- Returns tuple of `(chunk_text, embedding_vectors)` for vector store population

#### Parallel Vector Store Creation

The `prepare_vector_store()` function in [all_rag_techniques/HyPE_Hypothetical_Prompt_Embeddings.ipynb:274-318]() handles concurrent processing:

- Uses `ThreadPoolExecutor` for parallel question generation across chunks
- Implements `tqdm` progress tracking for long-running processes
- Initializes `FAISS` vector store with `IndexFlatL2` for L2 distance similarity
- Creates `InMemoryDocstore` for fast document lookup
- Stores multiple embeddings per chunk via `add_embeddings()` method

#### Document Processing Pipeline

The `encode_pdf()` function in [all_rag_techniques/HyPE_Hypothetical_Prompt_Embeddings.ipynb:341-368]() orchestrates the full pipeline:

- Loads documents using `PyPDFLoader(path).load()`
- Applies `RecursiveCharacterTextSplitter` with configurable `chunk_size` and `chunk_overlap`
- Preprocesses text with `replace_t_with_space()` utility function
- Delegates to `prepare_vector_store()` for final vector store creation

#### HyPE Class Interface

The runnable script implementation in [all_rag_techniques_runnable_scripts/HyPE_Hypothetical_Prompt_Embeddings.py:21-47]() provides a clean class interface:

- `HyPE.__init__()` handles document encoding and retriever setup
- `HyPE.run(query)` provides the main query execution method
- Tracks processing time via `self.time_records` dictionary
- Creates `VectorStoreRetriever` with configurable `k` parameter for result count

Sources: [all_rag_techniques/HyPE_Hypothetical_Prompt_Embeddings.ipynb:215-318](), [all_rag_techniques_runnable_scripts/HyPE_Hypothetical_Prompt_Embeddings.py:21-108]()

## Performance Considerations

Query enhancement techniques can significantly improve retrieval performance but come with tradeoffs:

- **Latency vs. Quality**: Techniques like HyDE improve quality but increase latency
- **Storage vs. Flexibility**: Techniques like HyPE require more storage but offer better runtime performance
- **Preprocessing Overhead**: Techniques that shift work to indexing time require more upfront computation

For production systems, consider:

1. Implementing caching for query transformations
2. Parallelizing processing where possible
3. Monitoring LLM token usage for cost management
4. Periodically re-evaluating and refreshing generated questions/documents

The repository includes evaluation code to help measure the impact of these techniques on retrieval performance.

Sources: [all_rag_techniques/HyPE_Hypothetical_Prompt_Embeddings.ipynb:60-73]()

---

