<!-- source: DeepWiki mcp.deepwiki.com · repo NirDiamant/RAG_Techniques · page 7 Graph-Based RAG Architectures · fetched 2026-11-19 -->

# Graph-Based RAG Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/graph_rag.ipynb](all_rag_techniques/graph_rag.ipynb)
- [all_rag_techniques/raptor.ipynb](all_rag_techniques/raptor.ipynb)
- [all_rag_techniques/reranking.ipynb](all_rag_techniques/reranking.ipynb)

</details>



## Purpose and Scope

This page documents advanced RAG architectures that use graph structures to represent and navigate knowledge relationships. It covers:
- **GraphRAG**: Explicit knowledge graphs with concept-based edges and Dijkstra-like traversal
- **RAPTOR**: Hierarchical tree structures built through recursive summarization and clustering

For basic retrieval methods, see [Advanced Retrieval Methods](#5). For iterative refinement approaches, see [Iterative and Feedback-Driven RAG](#6). For self-correcting systems, see [Self-Correcting RAG Systems](#8).

---

## Overview of Graph-Based Approaches

Graph-based RAG architectures move beyond flat vector similarity search by creating structured representations of document relationships. Two primary approaches exist in this codebase:

| Approach | Structure | Edge Semantics | Traversal Method | Primary Use Case |
|----------|-----------|----------------|------------------|------------------|
| **GraphRAG** | Undirected graph | Similarity + shared concepts | Priority queue (Dijkstra-like) | Multi-hop reasoning across related chunks |
| **RAPTOR** | Hierarchical tree | Parent-child (summary-detail) | Top-down level traversal | Multi-scale information retrieval |

Both architectures leverage the FAISS vector store for efficient similarity search while adding graph structure for intelligent navigation.

Sources: [all_rag_techniques/graph_rag.ipynb:1-81](), [all_rag_techniques/raptor.ipynb:1-59]()

---

## GraphRAG Architecture

GraphRAG creates an explicit knowledge graph where nodes represent text chunks and edges encode both semantic similarity and shared conceptual relationships. The system uses NetworkX for graph operations and spaCy for concept extraction.

### System Architecture

```mermaid
graph TB
    subgraph Input["Input Processing"]
        PDF["PDF Documents"]
        Loader["PyPDFLoader"]
        DocProc["DocumentProcessor"]
        Splitter["RecursiveCharacterTextSplitter<br/>chunk_size=1000<br/>chunk_overlap=200"]
    end
    
    subgraph GraphBuild["Knowledge Graph Construction"]
        KG["KnowledgeGraph"]
        Nodes["_add_nodes()<br/>Creates graph nodes"]
        Embed["_create_embeddings()<br/>OpenAIEmbeddings"]
        Concepts["_extract_concepts()<br/>spaCy NER + LLM"]
        Edges["_add_edges()<br/>similarity_threshold=0.8"]
        Weight["_calculate_edge_weight()<br/>alpha=0.7, beta=0.3"]
    end
    
    subgraph Storage["Vector Storage"]
        FAISS["FAISS.from_documents()"]
        VectorStore["VectorStore"]
    end
    
    subgraph Query["Query Processing"]
        QE["QueryEngine"]
        Retrieve["_retrieve_relevant_documents()<br/>ContextualCompressionRetriever"]
        Expand["_expand_context()<br/>Dijkstra-like traversal"]
        PriorityQ["heapq priority queue"]
        Check["_check_answer()<br/>AnswerCheck.is_complete"]
    end
    
    subgraph Viz["Visualization"]
        Vis["Visualizer"]
        Trav["visualize_traversal()<br/>NetworkX spring_layout"]
    end
    
    PDF --> Loader
    Loader --> DocProc
    DocProc --> Splitter
    Splitter --> KG
    Splitter --> FAISS
    
    KG --> Nodes
    Nodes --> Embed
    Embed --> Concepts
    Concepts --> Edges
    Edges --> Weight
    
    FAISS --> VectorStore
    
    VectorStore --> QE
    KG --> QE
    QE --> Retrieve
    Retrieve --> Expand
    Expand --> PriorityQ
    PriorityQ --> Check
    
    QE --> Vis
    KG --> Trav
```

Sources: [all_rag_techniques/graph_rag.ipynb:210-267](), [all_rag_techniques/graph_rag.ipynb:288-483](), [all_rag_techniques/graph_rag.ipynb:521-779]()

### Core Classes and Their Roles

#### DocumentProcessor

The `DocumentProcessor` class handles initial document processing and embedding generation.

```mermaid
classDiagram
    class DocumentProcessor {
        +RecursiveCharacterTextSplitter text_splitter
        +OpenAIEmbeddings embeddings
        +process_documents(documents) tuple
        +create_embeddings_batch(texts, batch_size) ndarray
        +compute_similarity_matrix(embeddings) ndarray
    }
```

**Key methods:**
- `process_documents()`: Splits documents and creates FAISS vector store
- `create_embeddings_batch()`: Batches embedding requests (default batch_size=32)
- `compute_similarity_matrix()`: Computes cosine similarity for all embeddings

Sources: [all_rag_techniques/graph_rag.ipynb:210-267]()

#### KnowledgeGraph

The `KnowledgeGraph` class builds the graph structure using NetworkX, with concept extraction via spaCy and LLM.

```mermaid
graph TB
    subgraph ConceptExtraction["Concept Extraction Pipeline"]
        Content["Chunk Content"]
        SpaCy["spacy.load('en_core_web_sm')<br/>Named Entity Recognition"]
        Entities["Named Entities:<br/>PERSON, ORG, GPE, WORK_OF_ART"]
        LLM["LLM with structured output<br/>Concepts.concepts_list"]
        GeneralConcepts["General Concepts"]
        Lemma["WordNetLemmatizer<br/>_lemmatize_concept()"]
        Cache["concept_cache dict"]
    end
    
    subgraph EdgeCalculation["Edge Weight Calculation"]
        Sim["Cosine Similarity Score"]
        Shared["Shared Concepts Count"]
        Formula["alpha * similarity +<br/>beta * normalized_shared<br/>alpha=0.7, beta=0.3"]
        Threshold["edges_threshold = 0.8"]
    end
    
    Content --> SpaCy
    SpaCy --> Entities
    Content --> LLM
    LLM --> GeneralConcepts
    Entities --> Lemma
    GeneralConcepts --> Lemma
    Lemma --> Cache
    
    Cache --> Shared
    Sim --> Formula
    Shared --> Formula
    Formula --> Threshold
```

**Key attributes:**
- `graph`: NetworkX Graph instance storing nodes and edges
- `lemmatizer`: WordNetLemmatizer for concept normalization
- `concept_cache`: Dictionary caching extracted concepts to avoid redundant LLM calls
- `nlp`: spaCy model for NER
- `edges_threshold`: Similarity threshold (0.8) for edge creation

**Key methods:**
- `build_graph()`: Orchestrates the complete graph construction pipeline
- `_extract_concepts_and_entities()`: Combines spaCy NER with LLM concept extraction
- `_add_edges()`: Creates edges for node pairs exceeding similarity threshold
- `_calculate_edge_weight()`: Combines similarity (alpha=0.7) and shared concepts (beta=0.3)

Sources: [all_rag_techniques/graph_rag.ipynb:288-483]()

#### QueryEngine with Dijkstra-like Traversal

The `QueryEngine` implements intelligent graph traversal using a modified Dijkstra's algorithm.

```mermaid
graph TB
    subgraph Init["Initialization"]
        Query["User Query"]
        VectorRet["Vector Store<br/>similarity_search()"]
        InitDocs["Top-k Relevant Documents"]
        MapNodes["Map docs to graph nodes<br/>by content matching"]
        PQ["Initialize priority queue<br/>heapq with 1/similarity_score"]
    end
    
    subgraph Traversal["Graph Traversal Loop"]
        Pop["heapq.heappop()<br/>Get highest priority node"]
        AddContext["Add node content<br/>to expanded_context"]
        CheckAns["_check_answer()<br/>AnswerCheck.is_complete"]
        Complete{"Answer<br/>Complete?"}
        ProcessConcepts["Process node concepts<br/>Add to visited_concepts"]
        Neighbors["Explore graph.neighbors()"]
        CalcDist["distance = current_priority +<br/>1/edge_weight"]
        UpdateQ["Update distances dict<br/>heapq.heappush()"]
    end
    
    subgraph Output["Answer Generation"]
        FinalCheck{"Answer<br/>Found?"}
        GenAnswer["PromptTemplate +<br/>LLM.invoke()"]
        Return["Return answer,<br/>traversal_path,<br/>filtered_content"]
    end
    
    Query --> VectorRet
    VectorRet --> InitDocs
    InitDocs --> MapNodes
    MapNodes --> PQ
    
    PQ --> Pop
    Pop --> AddContext
    AddContext --> CheckAns
    CheckAns --> Complete
    Complete -->|Yes| FinalCheck
    Complete -->|No| ProcessConcepts
    ProcessConcepts --> Neighbors
    Neighbors --> CalcDist
    CalcDist --> UpdateQ
    UpdateQ --> Pop
    
    FinalCheck -->|Yes| Return
    FinalCheck -->|No| GenAnswer
    GenAnswer --> Return
```

**Traversal algorithm details** ([all_rag_techniques/graph_rag.ipynb:563-722]()):

1. **Initialization**: 
   - Retrieves top-k documents via `ContextualCompressionRetriever`
   - Maps documents to graph nodes by content matching
   - Initializes priority queue with `priority = 1/similarity_score`
   - Maintains `distances` dict tracking best path to each node

2. **Dijkstra-like exploration**:
   - Always processes highest priority (lowest distance) node first
   - Adds node content to `expanded_context`
   - Checks if context provides complete answer via `AnswerCheck` Pydantic model
   - Processes concepts and explores neighbors only if new concepts found
   - Updates neighbor priorities: `distance = current_priority + (1/edge_weight)`
   - Higher edge weights (stronger connections) result in lower distance increases

3. **Termination**:
   - Stops when complete answer found OR priority queue exhausted
   - Generates final answer using accumulated context if no early termination

**Key differences from standard Dijkstra**:
- Uses inverse weights (1/edge_weight) to favor strong connections
- Incorporates concept novelty checks to avoid redundant exploration
- Includes incremental answer completeness checking
- Prioritizes information density over shortest path

Sources: [all_rag_techniques/graph_rag.ipynb:521-779]()

#### Visualizer

The `Visualizer` class creates visual representations of the knowledge graph and traversal paths.

**Key methods:**
- `visualize_traversal()`: Uses NetworkX spring_layout and matplotlib
- Displays edge weights as color gradients
- Highlights traversal path with curved dashed arrows
- Marks start node (green) and end node (coral)

Sources: [all_rag_techniques/graph_rag.ipynb:800-932]()

### GraphRAG Orchestration

The main `GraphRAG` class coordinates all components:

```mermaid
sequenceDiagram
    participant User
    participant GraphRAG
    participant DocProc as DocumentProcessor
    participant KG as KnowledgeGraph
    participant QE as QueryEngine
    participant Viz as Visualizer
    
    User->>GraphRAG: process_documents(documents)
    GraphRAG->>DocProc: process_documents()
    DocProc-->>GraphRAG: splits, vector_store
    GraphRAG->>KG: build_graph(splits, llm, embeddings)
    Note over KG: Extract concepts<br/>Build edges<br/>Calculate weights
    GraphRAG->>QE: Initialize QueryEngine(vector_store, KG, llm)
    
    User->>GraphRAG: query(query_string)
    GraphRAG->>QE: query()
    Note over QE: Retrieve relevant docs<br/>Expand context<br/>Dijkstra traversal<br/>Check answer completeness
    QE-->>GraphRAG: response, traversal_path, filtered_content
    GraphRAG->>Viz: visualize_traversal(graph, traversal_path)
    Viz-->>User: Display visualization
    GraphRAG-->>User: Return response
```

**Initialization** ([all_rag_techniques/graph_rag.ipynb:948-967]()):
- `llm`: ChatOpenAI(model_name="gpt-4o-mini", temperature=0)
- `embedding_model`: OpenAIEmbeddings()
- `document_processor`: DocumentProcessor instance
- `knowledge_graph`: KnowledgeGraph instance
- `query_engine`: Initialized after document processing
- `visualizer`: Visualizer instance

Sources: [all_rag_techniques/graph_rag.ipynb:948-1001]()

---

## RAPTOR Architecture

RAPTOR (Recursive Abstractive Processing and Thematic Organization for Retrieval) creates a hierarchical tree structure through iterative clustering and summarization, storing all levels in a single FAISS vectorstore.

### System Architecture

```mermaid
graph TB
    subgraph TreeBuild["Tree Building Process"]
        Docs["Original Documents<br/>Level 0"]
        Embed1["embed_texts()<br/>OpenAIEmbeddings"]
        Cluster1["perform_clustering()<br/>GaussianMixture<br/>n_components=min(10, len/2)"]
        Summary1["summarize_texts()<br/>LLM per cluster"]
        Level1["Level 1 Summaries"]
        
        Embed2["embed_texts()"]
        Cluster2["perform_clustering()"]
        Summary2["summarize_texts()"]
        Level2["Level 2 Summaries"]
        
        Stop{"Reached<br/>single summary<br/>or max_levels?"}
    end
    
    subgraph Storage["Unified Vectorstore"]
        AllTexts["Combine all levels"]
        AllEmbeds["All embeddings"]
        AllMeta["Metadata:<br/>level, origin,<br/>parent_id, child_ids"]
        FAISS["FAISS.from_documents()"]
    end
    
    subgraph Retrieval["Hierarchical Retrieval"]
        Query["User Query"]
        TopLevel["Start at max_level"]
        Retrieve["similarity_search<br/>filter by level"]
        GetChildren["Extract child_ids<br/>from metadata"]
        NextLevel["Retrieve from<br/>level - 1"]
        Compress["ContextualCompressionRetriever<br/>LLMChainExtractor"]
    end
    
    Docs --> Embed1
    Embed1 --> Cluster1
    Cluster1 --> Summary1
    Summary1 --> Level1
    
    Level1 --> Embed2
    Embed2 --> Cluster2
    Cluster2 --> Summary2
    Summary2 --> Level2
    
    Level2 --> Stop
    Stop -->|No| Embed2
    Stop -->|Yes| AllTexts
    
    Docs --> AllTexts
    Level1 --> AllTexts
    Level2 --> AllTexts
    AllTexts --> AllEmbeds
    AllEmbeds --> AllMeta
    AllMeta --> FAISS
    
    Query --> TopLevel
    TopLevel --> Retrieve
    Retrieve --> GetChildren
    GetChildren --> NextLevel
    NextLevel --> Compress
```

Sources: [all_rag_techniques/raptor.ipynb:1-59](), [all_rag_techniques/raptor.ipynb:231-282]()

### Core Functions and Workflow

#### Tree Building with Metadata

The `build_raptor_tree()` function creates the hierarchical structure with parent-child relationships:

```mermaid
graph TB
    subgraph Level0["Level 0: Original Documents"]
        D1["Doc 1<br/>metadata: level=0, origin='original'"]
        D2["Doc 2<br/>metadata: level=0, origin='original'"]
        D3["Doc 3<br/>metadata: level=0, origin='original'"]
        D4["Doc 4<br/>metadata: level=0, origin='original'"]
    end
    
    subgraph Cluster["Clustering"]
        GMM["GaussianMixture<br/>n_components = min(10, len//2)"]
        C1["Cluster 0:<br/>D1, D2"]
        C2["Cluster 1:<br/>D3, D4"]
    end
    
    subgraph Level1["Level 1: Cluster Summaries"]
        S1["Summary 0<br/>metadata: level=1,<br/>child_ids=[D1.id, D2.id],<br/>id='summary_1_0'"]
        S2["Summary 1<br/>metadata: level=1,<br/>child_ids=[D3.id, D4.id],<br/>id='summary_1_1'"]
    end
    
    subgraph NextIteration["Iteration Continues"]
        Recurse["If len(summaries) > 1:<br/>Repeat clustering<br/>Create Level 2"]
    end
    
    D1 --> GMM
    D2 --> GMM
    D3 --> GMM
    D4 --> GMM
    
    GMM --> C1
    GMM --> C2
    
    C1 --> S1
    C2 --> S2
    
    S1 --> Recurse
    S2 --> Recurse
```

**Key implementation details** ([all_rag_techniques/raptor.ipynb:231-282]()):

1. **Metadata structure**:
   - `level`: Integer indicating tree level (0 = original documents)
   - `origin`: String describing document source (e.g., "summary_of_cluster_2_level_1")
   - `parent_id`: Reference to parent node (None for level 0)
   - `child_ids`: List of child node IDs (for summaries)
   - `id`: Unique identifier (format: "summary_{level}_{cluster}")

2. **Clustering parameters**:
   - Uses `GaussianMixture` from scikit-learn
   - `n_clusters = min(10, len(current_texts) // 2)`
   - Ensures at least 2 texts per cluster on average

3. **Stopping condition**:
   - Reaches single summary OR
   - Reaches `max_levels` (default=3)

4. **Output**: Dictionary mapping level indices to DataFrames containing:
   - `text`: Document/summary content
   - `embedding`: Vector embedding
   - `cluster`: Cluster assignment
   - `metadata`: Full metadata dict

Sources: [all_rag_techniques/raptor.ipynb:231-282]()

#### Vectorstore Construction

The `build_vectorstore()` function creates a unified FAISS index containing all tree levels:

**Process** ([all_rag_techniques/raptor.ipynb:297-315]()):
1. Iterate through all levels in `tree_results`
2. Extract texts, embeddings, and metadata from each DataFrame
3. Create `Document` objects with `page_content` and `metadata`
4. Build single FAISS index via `FAISS.from_documents()`

**Key advantage**: Single similarity search retrieves from all abstraction levels simultaneously, allowing the retrieval strategy to decide which levels to use.

Sources: [all_rag_techniques/raptor.ipynb:297-315]()

#### Retrieval Strategies

RAPTOR implements two complementary retrieval strategies:

**1. Tree Traversal Retrieval** ([all_rag_techniques/raptor.ipynb:330-359]()):

```mermaid
graph TB
    subgraph TreeTraversal["tree_traversal_retrieval()"]
        Start["Start at max_level"]
        Search["similarity_search_by_vector<br/>filter: metadata['level'] == level<br/>and id in parent_ids"]
        GetDocs["Get top-k documents"]
        ExtractChildren["Extract child_ids<br/>from retrieved docs"]
        CheckLevel{"level == 0?"}
        RecurseDown["Call retrieve_level()<br/>with level-1 and child_ids"]
        Combine["Combine docs from<br/>all levels"]
    end
    
    Start --> Search
    Search --> GetDocs
    GetDocs --> CheckLevel
    CheckLevel -->|No| ExtractChildren
    ExtractChildren --> RecurseDown
    RecurseDown --> Combine
    CheckLevel -->|Yes| Combine
```

This strategy follows the tree structure, ensuring retrieved documents are semantically connected through parent-child relationships.

**2. Hierarchical Retrieval** ([all_rag_techniques/raptor.ipynb:407-429]()):

```mermaid
graph TB
    subgraph HierarchicalRetrieval["hierarchical_retrieval()"]
        Init["Start: level = max_level"]
        Retrieve["retriever.get_relevant_documents()<br/>filter: metadata['level'] == level"]
        Collect["Collect documents"]
        CheckLevel{"level > 0?"}
        ExtractChildren["Extract child_ids"]
        ModQuery["Append to query:<br/>AND id:(child_id1 OR child_id2...)"]
        Decrement["level = level - 1"]
        Loop["Continue loop"]
        Done["Return all_retrieved_docs"]
    end
    
    Init --> Retrieve
    Retrieve --> Collect
    Collect --> CheckLevel
    CheckLevel -->|Yes| ExtractChildren
    ExtractChildren --> ModQuery
    ModQuery --> Decrement
    Decrement --> Loop
    Loop --> Retrieve
    CheckLevel -->|No| Done
```

This strategy starts at the highest abstraction level and progressively retrieves more detailed information by following child relationships.

**Contextual Compression** ([all_rag_techniques/raptor.ipynb:374-392]()):

Both strategies benefit from `ContextualCompressionRetriever`:
- Uses `LLMChainExtractor.from_llm()` to extract relevant portions
- Custom prompt focuses extraction on query-relevant information
- Reduces noise in final context passed to generation

Sources: [all_rag_techniques/raptor.ipynb:330-429]()

#### Query Processing Pipeline

The `raptor_query()` function orchestrates the complete retrieval and generation process:

```mermaid
sequenceDiagram
    participant User
    participant RQ as raptor_query()
    participant HR as hierarchical_retrieval()
    participant Retriever as ContextualCompressionRetriever
    participant LLM as ChatOpenAI
    
    User->>RQ: query string
    RQ->>HR: query, retriever, max_level
    
    loop For each level (max to 0)
        HR->>Retriever: get_relevant_documents(query, filter=level)
        Retriever-->>HR: level_docs
        HR->>HR: Extract child_ids
        HR->>HR: Modify query to include child_ids
    end
    
    HR-->>RQ: all_retrieved_docs
    
    RQ->>RQ: Combine docs into context
    RQ->>LLM: PromptTemplate + context + question
    LLM-->>RQ: Generated answer
    
    RQ->>RQ: Build result dict:<br/>query, retrieved_documents,<br/>context_used, answer
    RQ-->>User: result
```

**Result structure** ([all_rag_techniques/raptor.ipynb:444-483]()):
```python
{
    "query": str,
    "retrieved_documents": List[Dict],  # With metadata including tree level
    "num_docs_retrieved": int,
    "context_used": str,
    "answer": str,
    "model_used": str
}
```

Each retrieved document includes:
- `index`: Position in retrieval ranking
- `content`: Document text
- `metadata`: Full metadata including `level`, `origin`, `child_ids`
- `similarity_score`: Relevance score

Sources: [all_rag_techniques/raptor.ipynb:444-507]()

### Helper Functions

**Embedding and clustering utilities** ([all_rag_techniques/raptor.ipynb:174-214]()):
- `extract_text()`: Handles both strings and `AIMessage` objects
- `embed_texts()`: Batches OpenAI embedding requests
- `perform_clustering()`: Wraps `GaussianMixture` with logging
- `summarize_texts()`: Uses LLM to generate cluster summaries
- `visualize_clusters()`: PCA reduction for 2D visualization

Sources: [all_rag_techniques/raptor.ipynb:174-214]()

---

## Comparison: GraphRAG vs RAPTOR

| Aspect | GraphRAG | RAPTOR |
|--------|----------|---------|
| **Structure** | Undirected graph with weighted edges | Hierarchical tree with parent-child links |
| **Node semantics** | Text chunks (uniform level) | Mixed: original docs + summaries at multiple levels |
| **Edge semantics** | Similarity (α=0.7) + shared concepts (β=0.3) | Parent-child relationships (summary↔detail) |
| **Graph library** | NetworkX `Graph()` | Implicit via metadata (stored in FAISS) |
| **Concept extraction** | spaCy NER + LLM-based extraction | Not used (relies on clustering) |
| **Clustering** | None (flat structure) | `GaussianMixture` at each level |
| **Traversal** | Dijkstra-like with priority queue | Top-down level traversal |
| **Storage** | FAISS for vectors + NetworkX for graph | Single FAISS index with level-tagged metadata |
| **Retrieval start** | Initial vector search → expand via graph | Highest abstraction level → drill down |
| **Stopping condition** | Answer completeness check | Fixed retrieval strategy |
| **Best for** | Multi-hop reasoning, concept-connected information | Multi-scale queries, broad-to-specific exploration |

Sources: [all_rag_techniques/graph_rag.ipynb:1-81](), [all_rag_techniques/raptor.ipynb:1-59]()

---

## Implementation Patterns and Code Reuse

### Shared Infrastructure

Both architectures leverage common components from the RAG ecosystem:

```mermaid
graph TB
    subgraph Shared["Shared Components"]
        FAISS["FAISS<br/>Primary vector store"]
        OpenAIEmbed["OpenAIEmbeddings<br/>text-embedding-ada-002"]
        ChatOpenAI["ChatOpenAI<br/>gpt-4o-mini"]
        RecursiveSplit["RecursiveCharacterTextSplitter<br/>chunk_size=1000"]
        ContextComp["ContextualCompressionRetriever<br/>LLMChainExtractor"]
        PyPDF["PyPDFLoader"]
    end
    
    subgraph GraphRAGOnly["GraphRAG-Specific"]
        NetworkX["NetworkX Graph"]
        SpaCy["spaCy NER<br/>en_core_web_sm"]
        WordNet["WordNetLemmatizer"]
        Matplotlib["matplotlib visualization"]
    end
    
    subgraph RAPTOROnly["RAPTOR-Specific"]
        GMM["GaussianMixture<br/>scikit-learn"]
        PCA["PCA visualization"]
        Pandas["pandas DataFrames"]
    end
    
    Shared -.-> GraphRAGOnly
    Shared -.-> RAPTOROnly
```

**Package dependencies:**

GraphRAG ([all_rag_techniques/graph_rag.ipynb:108-109]()):
```
faiss-cpu futures langchain langchain-openai matplotlib 
networkx nltk numpy python-dotenv scikit-learn spacy tqdm
```

RAPTOR ([all_rag_techniques/raptor.ipynb:86-88]()):
```
faiss-cpu langchain langchain-openai matplotlib numpy 
pandas python-dotenv scikit-learn
```

Sources: [all_rag_techniques/graph_rag.ipynb:108-195](), [all_rag_techniques/raptor.ipynb:86-139]()

### Pydantic Models for Structured Output

Both implementations use Pydantic models with LangChain's `with_structured_output()` for reliable LLM responses:

**GraphRAG models** ([all_rag_techniques/graph_rag.ipynb:283-286](), [all_rag_techniques/graph_rag.ipynb:515-518]()):
```python
class Concepts(BaseModel):
    concepts_list: List[str] = Field(description="List of concepts")

class AnswerCheck(BaseModel):
    is_complete: bool = Field(description="Whether the current context provides a complete answer")
    answer: str = Field(description="The current answer based on the context, if any")
```

Usage pattern:
```python
concept_chain = concept_extraction_prompt | llm.with_structured_output(Concepts)
answer_check_chain = answer_check_prompt | llm.with_structured_output(AnswerCheck)
```

This pattern ensures type-safe LLM responses and eliminates parsing errors.

Sources: [all_rag_techniques/graph_rag.ipynb:283-286](), [all_rag_techniques/graph_rag.ipynb:515-518]()

### Document Loading and Chunking

Standard pattern across both architectures:

```python
loader = PyPDFLoader(path)
documents = loader.load()
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
splits = text_splitter.split_documents(documents)
```

**Note**: RAPTOR extracts text content ([all_rag_techniques/raptor.ipynb:560-562]()):
```python
texts = [doc.page_content for doc in documents]
```

Sources: [all_rag_techniques/graph_rag.ipynb:1032-1034](), [all_rag_techniques/raptor.ipynb:560-562]()

---

## Usage Examples

### GraphRAG Complete Workflow

```python
# Initialize system
graph_rag = GraphRAG()

# Process documents (offline)
loader = PyPDFLoader("data/Understanding_Climate_Change.pdf")
documents = loader.load()
graph_rag.process_documents(documents)  # Builds graph + vectorstore

# Query (online)
query = "what is the main cause of climate change?"
response = graph_rag.query(query)  # Returns answer + visualizes traversal
```

**Output includes:**
- Traversal log showing each node visited with concepts
- Answer completeness checks at each step
- Token usage statistics
- Visualization of graph with highlighted traversal path

Sources: [all_rag_techniques/graph_rag.ipynb:1050-1051](), [all_rag_techniques/graph_rag.ipynb:1075-1076](), [all_rag_techniques/graph_rag.ipynb:1086-1128]()

### RAPTOR Complete Workflow

```python
# Process documents and build tree (offline)
loader = PyPDFLoader("data/Understanding_Climate_Change.pdf")
documents = loader.load()
texts = [doc.page_content for doc in documents]

tree_results = build_raptor_tree(texts, max_levels=3)
vectorstore = build_vectorstore(tree_results)
retriever = create_retriever(vectorstore)

# Query (online)
max_level = 3
query = "What is the greenhouse effect?"
result = raptor_query(query, retriever, max_level)
print_query_details(result)  # Shows docs from each level, context, answer
```

**Output includes:**
- Documents retrieved from each tree level
- Metadata showing tree level, origin, and parent-child relationships
- Context assembled from multi-level retrieval
- Final generated answer

Sources: [all_rag_techniques/raptor.ipynb:578-580](), [all_rag_techniques/raptor.ipynb:588-600](), [all_rag_techniques/raptor.ipynb:615-620]()

---

## Performance Considerations

### GraphRAG

**Computational costs:**
- **Graph construction**: O(n²) for similarity matrix and edge evaluation where n = number of chunks
- **Concept extraction**: n LLM calls (parallelized via `ThreadPoolExecutor`)
- **Query traversal**: O(n log n) in worst case (priority queue operations)

**Optimization techniques** ([all_rag_techniques/graph_rag.ipynb:300-304]()):
- `concept_cache` dictionary prevents redundant LLM calls for duplicate content
- Edge threshold (0.8) reduces graph density
- Multi-threading for concept extraction via `ThreadPoolExecutor`

**Memory requirements:**
- NetworkX graph holds all nodes and edges in memory
- FAISS vector store for initial retrieval
- Complete graph traversal history for visualization

Sources: [all_rag_techniques/graph_rag.ipynb:288-483]()

### RAPTOR

**Computational costs:**
- **Tree building**: O(n log n) per level for clustering; levels = O(log n) typically
- **Summarization**: Number of clusters × LLM calls per level
- **Retrieval**: O(log n) for hierarchical traversal through levels

**Storage efficiency** ([all_rag_techniques/raptor.ipynb:297-315]()):
- Single FAISS index contains all levels (no separate indices)
- Metadata overhead for parent-child relationships
- Total documents in vectorstore ≈ n + n/c + n/c² + ... where c = average cluster size

**Optimization techniques:**
- Adaptive cluster count: `min(10, len(texts) // 2)` prevents over-clustering
- Batch embedding generation
- Early stopping when single summary reached

Sources: [all_rag_techniques/raptor.ipynb:231-315]()

---

## Evaluation and Testing

Both architectures use the evaluation framework documented in [Evaluation and Quality Assurance](#10).

**Evaluation imports** ([all_rag_techniques/graph_rag.ipynb:183-184](), [all_rag_techniques/raptor.ipynb:131-132]()):
```python
from helper_functions import *
from evaluation.evalute_rag import *
```

**Metrics applicable to graph-based RAG:**
- **Faithfulness**: Do answers stay grounded in traversed/retrieved content?
- **Contextual Relevancy**: Are the retrieved nodes/summaries relevant?
- **Answer Relevancy**: Does multi-hop traversal improve answer quality?

**GraphRAG-specific metrics:**
- Traversal path length
- Concept coverage (visited vs. total concepts)
- Answer completeness at each traversal step

**RAPTOR-specific metrics:**
- Level distribution of retrieved documents
- Summary quality at each tree level
- Parent-child relationship preservation

Sources: [all_rag_techniques/graph_rag.ipynb:183-184](), [all_rag_techniques/raptor.ipynb:131-132]()

---

## Related Techniques

Graph-based architectures complement other advanced RAG techniques:

- **Contextual Compression** ([all_rag_techniques/graph_rag.ipynb:775-777](), [all_rag_techniques/raptor.ipynb:374-392]()): Both use `ContextualCompressionRetriever` with `LLMChainExtractor` to refine retrieved content
- **Reranking** ([all_rag_techniques/reranking.ipynb:209-236]()): Can be applied after graph traversal/tree retrieval to further refine results
- **Hierarchical Indices** (see [Hierarchical Indices](#5.3)): RAPTOR implements this pattern via tree structure
- **Adaptive Retrieval** (see [Adaptive Retrieval](#5.4)): Could route queries to GraphRAG vs. RAPTOR based on query type

The graph-based approaches enable more sophisticated retrieval patterns that leverage document relationships rather than relying solely on vector similarity.

Sources: [all_rag_techniques/graph_rag.ipynb:775-777](), [all_rag_techniques/raptor.ipynb:374-392](), [all_rag_techniques/reranking.ipynb:1-49]()

---

