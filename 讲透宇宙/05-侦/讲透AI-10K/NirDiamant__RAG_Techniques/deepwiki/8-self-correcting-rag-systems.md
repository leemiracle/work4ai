<!-- source: DeepWiki mcp.deepwiki.com · repo NirDiamant/RAG_Techniques · page 8 Self-Correcting RAG Systems · fetched 2026-11-19 -->

# Self-Improving RAG Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/crag.ipynb](all_rag_techniques/crag.ipynb)
- [all_rag_techniques/self_rag.ipynb](all_rag_techniques/self_rag.ipynb)

</details>



## Purpose and Scope

This page documents the self-improving RAG techniques implemented in the RAG_Techniques repository. These techniques go beyond static retrieval approaches to create dynamic systems that can evaluate their own performance, correct errors, and adapt their behavior based on feedback and self-assessment.

The primary techniques covered in this document are:
1. Self-RAG: Self-evaluating RAG with dynamic retrieval decisions
2. CRAG: Corrective RAG with error correction mechanisms  
3. Adaptive Retrieval: Query-type aware retrieval strategies

## Overview of Self-Improving RAG Systems

Self-improving RAG systems represent advanced approaches that enhance retrieval quality through self-evaluation, error correction, and adaptive behavior. Unlike static implementations that perform fixed retrieval operations, these techniques introduce mechanisms for the system to assess its own performance, detect when corrections are needed, and dynamically adjust its behavior to improve results.

These systems implement several key self-improvement mechanisms:
- **Self-evaluation**: Assessing the quality and relevance of retrieved information
- **Dynamic retrieval decisions**: Determining when retrieval is necessary or sufficient
- **Error correction**: Detecting and correcting poor retrieval results
- **Adaptive strategies**: Adjusting retrieval approaches based on query characteristics
- **Performance feedback**: Learning from previous interactions to improve future responses

### Self-Improving RAG Architecture

```mermaid
flowchart TD
    subgraph "Self-Improving RAG Techniques"
        SelfRAG["Self-RAG"]
        CRAG["Corrective RAG (CRAG)"]
        AdaptiveRAG["Adaptive Retrieval"]
    end
    
    subgraph "Self-Evaluation Components"
        RetrievalDecision["retrieval_chain"]
        RelevanceEval["relevance_chain"]
        SupportAssess["support_chain"]
        UtilityEval["utility_chain"]
    end
    
    subgraph "Correction Mechanisms"
        RetrievalEvaluator["retrieval_evaluator()"]
        KnowledgeRefinement["knowledge_refinement()"]
        WebSearch["DuckDuckGoSearchResults"]
        QueryRewriter["rewrite_query()"]
    end
    
    subgraph "Adaptive Strategies"
        QueryClassifier["QueryClassifier"]
        FactualStrategy["FactualRetrievalStrategy"]
        AnalyticalStrategy["AnalyticalRetrievalStrategy"]
        OpinionStrategy["OpinionRetrievalStrategy"]
        ContextualStrategy["ContextualRetrievalStrategy"]
    end
    
    SelfRAG --> RetrievalDecision
    SelfRAG --> RelevanceEval
    SelfRAG --> SupportAssess
    SelfRAG --> UtilityEval
    
    CRAG --> RetrievalEvaluator
    CRAG --> KnowledgeRefinement
    CRAG --> WebSearch
    CRAG --> QueryRewriter
    
    AdaptiveRAG --> QueryClassifier
    QueryClassifier --> FactualStrategy & AnalyticalStrategy & OpinionStrategy & ContextualStrategy
```

Sources: [all_rag_techniques/self_rag.ipynb:206-250](), [all_rag_techniques/crag.ipynb:233-274](), [all_rag_techniques/adaptive_retrieval.ipynb:186-202]()

## Self-RAG: Self-Evaluating Retrieval

Self-RAG implements a multi-step self-evaluation process that dynamically decides whether retrieval is necessary, evaluates the relevance of retrieved documents, and assesses the quality of generated responses.

### Self-RAG Process Flow

The Self-RAG system follows a comprehensive evaluation workflow:

1. **Retrieval Decision**: Determines if retrieval is necessary for the given query
2. **Document Retrieval**: Fetches relevant documents when needed  
3. **Relevance Evaluation**: Assesses retrieved document relevance to the query
4. **Response Generation**: Creates responses using relevant contexts
5. **Support Assessment**: Evaluates how well responses are supported by context
6. **Utility Evaluation**: Rates the usefulness of generated responses

### Self-RAG Implementation Architecture

```mermaid
flowchart TD
    Query["Query Input"] --> RetrievalDecision["retrieval_chain.invoke()"]
    RetrievalDecision -->|"Yes"| DocumentRetrieval["vectorstore.similarity_search()"]
    RetrievalDecision -->|"No"| DirectGeneration["generation_chain.invoke()"]
    
    DocumentRetrieval --> RelevanceEval["relevance_chain.invoke()"]
    RelevanceEval -->|"Relevant"| ResponseGen["generation_chain.invoke()"]
    RelevanceEval -->|"Irrelevant"| DirectGeneration
    
    ResponseGen --> SupportAssess["support_chain.invoke()"]
    SupportAssess --> UtilityEval["utility_chain.invoke()"]
    
    SupportAssess --> ResponseSelection["Select best response"]
    UtilityEval --> ResponseSelection
    
    DirectGeneration --> FinalResponse["Return response"]
    ResponseSelection --> FinalResponse
```

### Core Self-Evaluation Classes

The Self-RAG implementation uses structured output classes for each evaluation step:

| Class | Purpose | Output Format |
|-------|---------|---------------|
| `RetrievalResponse` | Retrieval necessity decision | "Yes" or "No" |
| `RelevanceResponse` | Document relevance assessment | "Relevant" or "Irrelevant" |
| `GenerationResponse` | Response generation | Generated text |
| `SupportResponse` | Context support evaluation | "Fully supported", "Partially supported", "No support" |
| `UtilityResponse` | Response utility rating | Integer score 1-5 |

Sources: [all_rag_techniques/self_rag.ipynb:14-63](), [all_rag_techniques/self_rag.ipynb:206-250](), [all_rag_techniques/self_rag.ipynb:257-332]()

## CRAG: Corrective Retrieval-Augmented Generation

CRAG extends standard RAG by implementing dynamic correction mechanisms that evaluate retrieved information quality and automatically correct the retrieval process when needed. The system combines local knowledge bases with web search to ensure accurate and current information.

### CRAG Correction Logic

CRAG uses relevance scoring to determine the appropriate action:

| Relevance Score | Action | Implementation |
|----------------|--------|----------------|
| > 0.7 | **Correct**: Use retrieved document | Use most relevant document as-is |
| < 0.3 | **Incorrect**: Perform web search | Replace with web search results |
| 0.3 - 0.7 | **Ambiguous**: Combine sources | Merge retrieved document with web search |

### CRAG Process Architecture

```mermaid
flowchart TD
    Query["User Query"] --> DocumentRetrieval["retrieve_documents()"]
    DocumentRetrieval --> EvaluateRelevance["evaluate_documents()"]
    
    EvaluateRelevance -->|"Score > 0.7"| UseDocument["Use retrieved document"]
    EvaluateRelevance -->|"Score < 0.3"| WebSearch["perform_web_search()"]
    EvaluateRelevance -->|"0.3 ≤ Score ≤ 0.7"| CombineSources["Combine document + web search"]
    
    WebSearch --> QueryRewriter["rewrite_query()"]
    QueryRewriter --> DuckDuckGo["search.run()"]
    DuckDuckGo --> KnowledgeRefinement["knowledge_refinement()"]
    
    CombineSources --> KnowledgeRefinement
    CombineSources --> UseDocument
    
    UseDocument --> ResponseGen["generate_response()"]
    KnowledgeRefinement --> ResponseGen
    ResponseGen --> FinalResponse["Return response with sources"]
```

### CRAG Core Functions

The CRAG implementation provides several key correction functions:

- `retrieval_evaluator(query, document)`: Scores document relevance (0-1 scale)
- `knowledge_refinement(document)`: Extracts key information as bullet points  
- `rewrite_query(query)`: Optimizes queries for web search
- `parse_search_results(results)`: Processes web search results
- `crag_process(query, faiss_index)`: Orchestrates the complete correction workflow

Sources: [all_rag_techniques/crag.ipynb:14-73](), [all_rag_techniques/crag.ipynb:233-274](), [all_rag_techniques/crag.ipynb:315-393](), [all_rag_techniques/crag.ipynb:399-461]()

## Adaptive Retrieval as Self-Improvement

Adaptive Retrieval represents another form of self-improving RAG by dynamically adjusting retrieval strategies based on query classification. This technique recognizes that different types of questions require different retrieval approaches for optimal results.

### Adaptive Query Classification

The `QueryClassifier` categorizes queries into four types, each triggering different self-improving behaviors:

| Query Type | Self-Improvement Strategy | Implementation |
|------------|--------------------------|----------------|
| Factual | Enhanced query precision + LLM ranking | `FactualRetrievalStrategy.retrieve()` |
| Analytical | Multi-aspect sub-queries + diversity selection | `AnalyticalRetrievalStrategy.retrieve()` |
| Opinion | Viewpoint identification + perspective balancing | `OpinionRetrievalStrategy.retrieve()` |
| Contextual | Context incorporation + context-aware ranking | `ContextualRetrievalStrategy.retrieve()` |

### Adaptive Self-Improvement Architecture

The adaptive system implements self-improvement through strategy-specific optimizations:

1. `QueryClassifier` - Uses LLM to classify query types
2. `BaseRetrievalStrategy` - Provides common retrieval infrastructure
3. Strategy implementations with self-improving behaviors:
   - `FactualRetrievalStrategy` - LLM query enhancement and relevance scoring
   - `AnalyticalRetrievalStrategy` - Sub-query generation and diversity optimization
   - `OpinionRetrievalStrategy` - Viewpoint detection and balanced selection
   - `ContextualRetrievalStrategy` - Context-aware query modification
4. `AdaptiveRetriever` - Routes queries to optimal strategies
5. `AdaptiveRAG` - Orchestrates the complete adaptive system

### Adaptive Self-Improvement Flow

```mermaid
flowchart TD
    UserQuery["User Query"] --> QueryClassifier["QueryClassifier.classify()"]
    QueryClassifier -- "Factual" --> FactualStrategy["FactualRetrievalStrategy.retrieve()"]
    QueryClassifier -- "Analytical" --> AnalyticalStrategy["AnalyticalRetrievalStrategy.retrieve()"]
    QueryClassifier -- "Opinion" --> OpinionStrategy["OpinionRetrievalStrategy.retrieve()"] 
    QueryClassifier -- "Contextual" --> ContextualStrategy["ContextualRetrievalStrategy.retrieve()"]
    
    FactualStrategy --> EnhanceQuery["enhanced_query_prompt | self.llm"]
    EnhanceQuery --> DBSimilarity1["self.db.similarity_search()"]
    DBSimilarity1 --> LLMRanking1["ranking_chain.invoke()"]
    
    AnalyticalStrategy --> SubQueries["sub_queries_chain.invoke()"]
    SubQueries --> MultiRetrieve["Multiple self.db.similarity_search()"]
    MultiRetrieve --> DiversitySelection["diversity_chain.invoke()"]
    
    OpinionStrategy --> ViewpointID["viewpoints_chain.invoke()"]
    ViewpointID --> PerspectiveQueries["Viewpoint-based queries"]
    PerspectiveQueries --> DBSimilarity2["self.db.similarity_search()"]
    DBSimilarity2 --> OpinionSelection["opinion_chain.invoke()"]
    
    ContextualStrategy --> ContextIncorporation["context_chain.invoke()"]
    ContextIncorporation --> DBSimilarity3["self.db.similarity_search()"]
    DBSimilarity3 --> ContextAwareRanking["ranking_chain.invoke()"]
    
    LLMRanking1 & DiversitySelection & OpinionSelection & ContextAwareRanking --> AdaptiveRetriever["AdaptiveRetriever.get_relevant_documents()"]
    
    AdaptiveRetriever --> RAGResponse["self.llm_chain.invoke()"]
```

Sources: [all_rag_techniques/adaptive_retrieval.ipynb:247-278](), [all_rag_techniques/adaptive_retrieval.ipynb:300-332](), [all_rag_techniques/adaptive_retrieval.ipynb:348-377](), [all_rag_techniques/adaptive_retrieval.ipynb:393-427]()

## Implementation Architecture

### Self-RAG Implementation

The Self-RAG system is implemented through the `self_rag()` function that orchestrates the complete self-evaluation workflow:

```
def self_rag(query, vectorstore, top_k=3):
    # Step 1: Determine if retrieval is necessary
    retrieval_decision = retrieval_chain.invoke({"query": query}).response
    
    if retrieval_decision == 'yes':
        # Steps 2-6: Full retrieval and evaluation pipeline
        docs = vectorstore.similarity_search(query, k=top_k)
        # Relevance evaluation, response generation, support assessment, utility evaluation
        # Select best response based on support and utility scores
    else:
        # Generate without retrieval
        return generation_chain.invoke({"query": query, "context": "No retrieval necessary."})
```

### CRAG Implementation

The CRAG system is implemented through the `crag_process()` function that handles dynamic correction:

```
def crag_process(query: str, faiss_index: FAISS) -> str:
    # Retrieve and evaluate documents
    retrieved_docs = retrieve_documents(query, faiss_index)
    eval_scores = evaluate_documents(query, retrieved_docs)
    max_score = max(eval_scores)
    
    # Dynamic correction based on relevance scores
    if max_score > 0.7:
        # Use retrieved document
    elif max_score < 0.3:
        # Perform web search correction
    else:
        # Combine retrieved document and web search
```

### Adaptive Retrieval Implementation

The `AdaptiveRetriever` routes queries to specialized strategies based on automatic classification:

```
class AdaptiveRetriever:
    def __init__(self, texts: List[str]):
        self.classifier = QueryClassifier()
        self.strategies = {
            "Factual": FactualRetrievalStrategy(texts),
            "Analytical": AnalyticalRetrievalStrategy(texts),
            "Opinion": OpinionRetrievalStrategy(texts),
            "Contextual": ContextualRetrievalStrategy(texts)
        }

    def get_relevant_documents(self, query: str) -> List[Document]:
        category = self.classifier.classify(query)
        return self.strategies[category].retrieve(query)
```

Sources: [all_rag_techniques/self_rag.ipynb:261-332](), [all_rag_techniques/crag.ipynb:403-461](), [all_rag_techniques/adaptive_retrieval.ipynb:443-457]()

## Comparative Analysis of Self-Improving Techniques

### Technical Comparison

| Technique | Self-Improvement Mechanism | Correction Strategy | Implementation Complexity |
|-----------|----------------------------|---------------------|-------------------------|
| Self-RAG | Multi-step self-evaluation | Response quality assessment | High |
| CRAG | Relevance-based correction | Dynamic source switching | Medium-High |
| Adaptive Retrieval | Query-type optimization | Strategy adaptation | High |

### Performance Characteristics

| Technique | Latency Impact | API Cost | Use Cases |
|-----------|---------------|----------|-----------|
| Self-RAG | High (multiple LLM calls) | High | Quality-critical applications |
| CRAG | Medium (conditional web search) | Medium-High | Information currency requirements |
| Adaptive Retrieval | Medium (classification + strategy) | Medium | Diverse query environments |

### Integration Patterns

These self-improving techniques can be combined for enhanced capabilities:

- **Self-RAG + CRAG**: Use Self-RAG evaluation to trigger CRAG corrections
- **Adaptive + CRAG**: Apply CRAG corrections within specific adaptive strategies  
- **All Three**: Comprehensive self-improving system with classification, evaluation, and correction

Sources: [all_rag_techniques/self_rag.ipynb:49-63](), [all_rag_techniques/crag.ipynb:61-73](), [all_rag_techniques/adaptive_retrieval.ipynb:80-94]()

## Using Self-Improving RAG Systems

### Selection Criteria

| System Requirements | Recommended Technique | Justification |
|-------------------|---------------------|---------------|
| High-quality responses crucial | Self-RAG | Comprehensive evaluation pipeline |
| Information currency important | CRAG | Dynamic web search integration |
| Diverse query types | Adaptive Retrieval | Query-specific optimization |
| Resource-constrained environment | Adaptive Retrieval | Conditional complexity |
| Research/academic applications | Self-RAG + CRAG | Maximum accuracy and currency |

### Integration with Other RAG Techniques

Self-improving systems enhance other RAG techniques:

- **Query Enhancement**: Self-RAG evaluation can validate query transformations
- **Reranking**: CRAG relevance scoring complements reranking approaches
- **Context Enrichment**: Adaptive strategies can select optimal context enhancement methods
- **Hierarchical Systems**: Self-evaluation can guide tier selection in hierarchical indices

### Implementation Example

Combining Self-RAG evaluation with CRAG correction mechanisms:

```python
# Self-RAG determines if retrieval is needed
if self_rag_retrieval_decision(query) == 'yes':
    # CRAG performs corrective retrieval with evaluation
    response = crag_process(query, vectorstore)
    
    # Self-RAG evaluates the final response quality
    support_score = assess_support(response, context)
    utility_score = evaluate_utility(query, response)
    
    if support_score == 'no support' or utility_score < 3:
        # Trigger additional correction mechanisms
        response = perform_additional_correction(query, context)
```

Sources: [all_rag_techniques/self_rag.ipynb:266-332](), [all_rag_techniques/crag.ipynb:408-461]()

## Performance Considerations

Self-improving RAG systems provide enhanced quality at the cost of increased computational requirements:

### Resource Usage

| Technique | LLM Calls per Query | Network Requests | Memory Impact |
|-----------|-------------------|------------------|---------------|
| Self-RAG | 4-6 (evaluation chains) | 0-1 (retrieval only) | Low |
| CRAG | 2-4 (evaluation + refinement) | 1-2 (potential web search) | Medium |
| Adaptive Retrieval | 2-5 (classification + strategy) | 0-1 (retrieval only) | Low-Medium |

### Optimization Strategies

- **Caching**: Cache query classifications and relevance evaluations for similar queries
- **Thresholds**: Adjust Self-RAG evaluation thresholds to balance quality vs. speed
- **Conditional Processing**: Use simpler techniques for low-stakes queries
- **Batch Processing**: Group evaluations when possible to reduce API call overhead

### Configuration Options

Production implementations should provide configurable behavior:

```python
# Configurable Self-RAG thresholds
self_rag_config = {
    'retrieval_threshold': 0.5,  # When to trigger retrieval
    'relevance_threshold': 0.7,  # When documents are considered relevant
    'utility_threshold': 3       # Minimum acceptable utility score
}

# Configurable CRAG correction levels  
crag_config = {
    'high_relevance_threshold': 0.7,   # Use document as-is
    'low_relevance_threshold': 0.3,    # Trigger web search
    'enable_web_search': True          # Allow external search
}
```

Sources: [all_rag_techniques/self_rag.ipynb:261-332](), [all_rag_techniques/crag.ipynb:415-461]()

## Conclusion

Iterative and adaptive techniques represent a significant advancement in RAG systems, moving beyond static retrievals to dynamic approaches that can handle complex information needs more effectively. By incorporating mechanisms for adaptation and progressive refinement, these techniques substantially improve result quality at the cost of some additional complexity and processing time.

These techniques are particularly valuable for applications dealing with diverse query types or complex information needs that cannot be adequately addressed by simpler RAG systems.

Sources: [README.md:352-380](), [all_rag_techniques/adaptive_retrieval.ipynb:7-87]()

---

