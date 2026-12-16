<!-- source: DeepWiki mcp.deepwiki.com · repo NirDiamant/RAG_Techniques · page 6 Iterative and Feedback-Driven RAG · fetched 2026-11-19 -->

# Iterative and Feedback-Driven RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [all_rag_techniques/choose_chunk_size.ipynb](all_rag_techniques/choose_chunk_size.ipynb)
- [all_rag_techniques/retrieval_with_feedback_loop.ipynb](all_rag_techniques/retrieval_with_feedback_loop.ipynb)
- [all_rag_techniques/simple_rag.ipynb](all_rag_techniques/simple_rag.ipynb)

</details>



## Purpose and Scope

This document covers RAG systems that improve over time through user feedback and iterative refinement. The focus is on closed-loop systems where user feedback on response quality directly influences future retrieval and generation behavior.

For basic RAG implementations without feedback mechanisms, see [Simple RAG Implementation](#2.1). For evaluation frameworks that assess RAG quality but don't feed back into the system, see [Evaluation and Quality Assurance](#10).

## Overview

Iterative and Feedback-Driven RAG extends the traditional RAG pipeline by incorporating a continuous improvement mechanism. Unlike static RAG systems that maintain fixed retrieval patterns, feedback-driven systems adapt their behavior based on user satisfaction with generated responses. This creates a closed-loop system where each interaction potentially improves future performance.

The core principle is simple: collect explicit or implicit feedback on system outputs, analyze this feedback to understand what worked and what didn't, then adjust retrieval and generation strategies accordingly. This approach addresses a fundamental limitation of static RAG systems—they cannot learn from their mistakes or adapt to user preferences without retraining the underlying models.

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:1-74]()

## System Architecture

The feedback-driven RAG system consists of two main loops: the **operational loop** (query → retrieve → generate → respond) and the **feedback loop** (collect feedback → adjust relevance → fine-tune index).

```mermaid
graph TB
    subgraph "Operational Loop"
        Query["User Query"]
        Retrieve["retrieve_context_per_question()"]
        Generate["RetrievalQA.from_chain_type()"]
        Response["Generated Response"]
    end
    
    subgraph "Feedback Collection"
        UserFeedback["get_user_feedback()"]
        Store["store_feedback()<br/>feedback_data.json"]
    end
    
    subgraph "Feedback Application"
        Load["load_feedback_data()"]
        Adjust["adjust_relevance_scores()"]
        FineTune["fine_tune_index()"]
    end
    
    subgraph "Storage Layer"
        VectorStore["FAISS vectorstore"]
        FeedbackFile["data/feedback_data.json"]
    end
    
    subgraph "LLM Components"
        MainLLM["ChatOpenAI<br/>gpt-4o"]
        JudgeLLM["ChatOpenAI<br/>Relevance Evaluation"]
    end
    
    Query --> Retrieve
    VectorStore --> Retrieve
    Retrieve --> Generate
    MainLLM --> Generate
    Generate --> Response
    
    Response --> UserFeedback
    UserFeedback --> Store
    Store --> FeedbackFile
    
    FeedbackFile --> Load
    Load --> Adjust
    JudgeLLM --> Adjust
    Adjust --> Retrieve
    
    Load --> FineTune
    FineTune --> VectorStore
```

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:186-198](), [all_rag_techniques/retrieval_with_feedback_loop.ipynb:279-325](), [all_rag_techniques/retrieval_with_feedback_loop.ipynb:340-358]()

## Feedback Collection Mechanism

### Feedback Structure

User feedback is captured as structured data containing the query, response, relevance score, quality score, and optional comments. The `get_user_feedback()` function formats this information into a dictionary:

| Field | Type | Description |
|-------|------|-------------|
| `query` | string | The original user query |
| `response` | string | The system's generated response |
| `relevance` | integer (1-5) | How relevant the response was to the query |
| `quality` | integer (1-5) | The overall quality of the response |
| `comments` | string | Optional free-text feedback |

This structured format enables automated processing and analysis of feedback patterns. The 1-5 scale for relevance and quality provides sufficient granularity to distinguish between excellent, acceptable, and poor responses while remaining simple enough for users to provide quickly.

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:213-221](), [all_rag_techniques/retrieval_with_feedback_loop.ipynb:373-387]()

### Feedback Persistence

The `store_feedback()` function implements append-only storage to `data/feedback_data.json`. Each feedback entry is written as a single JSON line, creating a newline-delimited JSON (NDJSON) format:

```
{"query": "What is X?", "response": "...", "relevance": 5, "quality": 4, "comments": ""}
{"query": "How does Y work?", "response": "...", "relevance": 3, "quality": 3, "comments": "Missing details"}
```

This format supports efficient streaming reads and writes, allowing the system to process feedback without loading the entire history into memory. The `load_feedback_data()` function parses this file line-by-line, handling missing files gracefully by returning an empty list.

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:236-240](), [all_rag_techniques/retrieval_with_feedback_loop.ipynb:255-264]()

## Relevance Score Adjustment

### LLM-Based Feedback Evaluation

The `adjust_relevance_scores()` function implements the core feedback application logic. For each retrieved document and each piece of historical feedback, an LLM determines whether the feedback is relevant to the current query-document pair.

```mermaid
graph LR
    subgraph "Input"
        CurrentQuery["Current Query"]
        Document["Retrieved Document"]
        HistoricalFeedback["Historical Feedback"]
    end
    
    subgraph "Evaluation Pipeline"
        PromptTemplate["PromptTemplate<br/>relevance_prompt"]
        StructuredOutput["with_structured_output()<br/>Response BaseModel"]
        Decision["Yes/No Decision"]
    end
    
    subgraph "Score Adjustment"
        Filter["Filter Relevant<br/>Feedback"]
        Average["Calculate Average<br/>Relevance"]
        Multiply["Adjust Score:<br/>score *= avg/3"]
        Rerank["Sort by Adjusted<br/>Scores"]
    end
    
    CurrentQuery --> PromptTemplate
    Document --> PromptTemplate
    HistoricalFeedback --> PromptTemplate
    
    PromptTemplate --> StructuredOutput
    StructuredOutput --> Decision
    
    Decision --> Filter
    Filter --> Average
    Average --> Multiply
    Multiply --> Rerank
```

The relevance prompt provides the LLM with four pieces of information:
1. The current query
2. The historical query that generated the feedback
3. The document content (first 1000 characters)
4. The historical response

The LLM must determine if the historical feedback applies to the current context. This approach handles semantic similarity better than simple keyword matching—for example, feedback on "greenhouse effect" may be relevant to a query about "climate change causes."

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:279-325]()

### Score Adjustment Formula

For each document with relevant feedback, the system calculates:

```
adjusted_score = original_score × (average_relevance / 3)
```

Using 3 as the neutral point on a 1-5 scale means:
- High relevance (4-5): Boosts the score by 1.33x-1.67x
- Neutral relevance (3): Maintains the original score (1x)
- Low relevance (1-2): Reduces the score by 0.33x-0.67x

This multiplicative adjustment preserves the relative ordering among documents while incorporating feedback signals. Documents with consistently positive feedback rise in rankings, while those with negative feedback fall.

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:319-324]()

### Response BaseModel

The `Response` class enforces structured output from the LLM:

```python
class Response(BaseModel):
    answer: str = Field(..., title="The answer to the question. The options can be only 'Yes' or 'No'")
```

Using Pydantic's `BaseModel` with `with_structured_output()` ensures the LLM returns machine-parsable responses. This prevents ambiguous answers like "probably" or "it depends" that would complicate automated processing.

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:279-281]()

## Periodic Index Fine-Tuning

### High-Quality Response Integration

The `fine_tune_index()` function periodically updates the vectorstore by incorporating query-response pairs that received positive feedback (relevance ≥ 4 and quality ≥ 4):

```mermaid
graph TB
    subgraph "Feedback Filtering"
        AllFeedback["All Feedback<br/>from feedback_data.json"]
        Filter["Filter:<br/>relevance >= 4 AND<br/>quality >= 4"]
        GoodResponses["High-Quality<br/>Responses"]
    end
    
    subgraph "Document Creation"
        Combine["Concatenate:<br/>query + response"]
        AdditionalTexts["Additional<br/>Text Documents"]
    end
    
    subgraph "Index Update"
        OriginalContent["Original PDF<br/>Content"]
        Merge["Merge:<br/>original + additional"]
        NewVectorstore["encode_from_string()<br/>New FAISS Index"]
    end
    
    AllFeedback --> Filter
    Filter --> GoodResponses
    GoodResponses --> Combine
    Combine --> AdditionalTexts
    
    AdditionalTexts --> Merge
    OriginalContent --> Merge
    Merge --> NewVectorstore
```

This approach creates synthetic documents from validated query-response pairs. When future users ask similar questions, the retriever can now find these pre-validated responses directly, improving consistency and quality.

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:340-358]()

### Fine-Tuning Frequency

The notebook demonstrates manual invocation:

```python
# Periodically (e.g., daily or weekly), fine-tune the index
new_vectorstore = fine_tune_index(load_feedback_data(), content)
retriever = new_vectorstore.as_retriever()
```

Production systems would automate this based on:
- **Time triggers**: Daily/weekly scheduled updates
- **Volume triggers**: After accumulating N pieces of feedback
- **Quality triggers**: When average feedback scores drop below a threshold

More frequent updates provide faster adaptation but increase computational costs. The optimal frequency depends on query volume and feedback collection rate.

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:410-413]()

## Implementation Components

### Core Dependencies

The feedback-driven system builds on the standard RAG stack with additional components for feedback processing:

| Component | Purpose | Code Reference |
|-----------|---------|----------------|
| `PyPDFLoader` / `read_pdf_to_string()` | Document ingestion | simple_rag.ipynb:301-302 |
| `RecursiveCharacterTextSplitter` | Text chunking | simple_rag.ipynb:305-308 |
| `FAISS` | Vector storage and retrieval | simple_rag.ipynb:316 |
| `ChatOpenAI` | Response generation and evaluation | retrieval_with_feedback_loop.ipynb:196, 297 |
| `RetrievalQA` | Chain orchestration | retrieval_with_feedback_loop.ipynb:197 |
| `PromptTemplate` | Structured LLM prompts | retrieval_with_feedback_loop.ipynb:284-296 |
| JSON file I/O | Feedback persistence | retrieval_with_feedback_loop.ipynb:236-264 |

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:124-145]()

### Query Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant QAChain as "RetrievalQA<br/>qa_chain"
    participant Retriever as "vectorstore.as_retriever()"
    participant VectorStore as "FAISS"
    participant LLM as "ChatOpenAI<br/>gpt-4o"
    
    User->>QAChain: Submit query
    QAChain->>Retriever: get_relevant_documents()
    Retriever->>VectorStore: Similarity search
    VectorStore-->>Retriever: Retrieved docs
    Retriever-->>QAChain: Context documents
    QAChain->>LLM: Generate response<br/>with context
    LLM-->>QAChain: Generated answer
    QAChain-->>User: Return response
    
    User->>User: Evaluate response
    User->>System: Provide feedback<br/>(relevance, quality)
    System->>FeedbackFile: store_feedback()
    
    Note over System,FeedbackFile: Feedback persisted<br/>for future use
```

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:186-198](), [all_rag_techniques/retrieval_with_feedback_loop.ipynb:373-387]()

### Helper Functions Integration

The system leverages utilities from `helper_functions.py`:

- `read_pdf_to_string()`: Extracts text from PDF files
- `encode_from_string()`: Creates FAISS vectorstore from text
- `retrieve_context_per_question()`: Fetches relevant documents for a query
- `replace_t_with_space()`: Cleans text formatting issues

These functions abstract common RAG operations, allowing the feedback logic to focus on the novel aspects of continuous improvement rather than basic document processing.

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:136-137](), [all_rag_techniques/simple_rag.ipynb:189-193]()

## Comparison with Static RAG

### Key Differences

| Aspect | Static RAG | Feedback-Driven RAG |
|--------|-----------|---------------------|
| **Retrieval Strategy** | Fixed similarity search | Adjusted by historical feedback |
| **Index Contents** | Original documents only | Original + high-quality Q&A pairs |
| **Performance** | Constant over time | Improves with usage |
| **Complexity** | Lower implementation overhead | Requires feedback infrastructure |
| **Personalization** | None | Adapts to user preferences |
| **Storage Requirements** | Single vectorstore | Vectorstore + feedback history |

### When to Use Feedback-Driven RAG

Feedback-driven RAG is most beneficial when:

1. **High-value interactions**: The cost of poor responses is significant (e.g., medical advice, financial guidance)
2. **Recurring queries**: Users ask similar questions repeatedly, enabling accumulated learning
3. **Domain drift**: Information needs change over time, requiring system adaptation
4. **Quality requirements**: Accuracy and relevance are more important than response time
5. **User engagement**: Users are willing to provide feedback on response quality

Static RAG may be sufficient when:
- Query diversity is extremely high with little repetition
- Real-time performance is critical
- Feedback collection is impractical
- The knowledge base changes infrequently

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:61-74]()

## Evaluation Integration

### Relationship to Evaluation Frameworks

While this system collects user feedback for continuous improvement, it can also integrate with automated evaluation frameworks for quality monitoring:

- **DeepEval**: Can assess faithfulness and correctness of responses before presenting to users (see [DeepEval Framework](#10.1))
- **GroUSE**: Can validate that feedback-improved responses maintain grounding in source documents (see [GroUSE Evaluation Framework](#10.2))

The key distinction is that evaluation frameworks measure quality without affecting system behavior, while feedback mechanisms directly influence future retrieval and generation.

### Chunk Size Optimization

Feedback-driven systems benefit from proper chunk size selection. The evaluation methodology from `choose_chunk_size.ipynb` can identify optimal chunking parameters:

```mermaid
graph LR
    subgraph "Evaluation Process"
        ChunkSizes["Test Chunk Sizes<br/>128, 256, 512, etc."]
        Evaluate["evaluate_response_time_and_accuracy()"]
        Metrics["Faithfulness<br/>Relevancy<br/>Response Time"]
    end
    
    subgraph "Feedback Loop"
        UserFeedback["User Feedback<br/>relevance, quality"]
        Adjust["adjust_relevance_scores()"]
    end
    
    ChunkSizes --> Evaluate
    Evaluate --> Metrics
    
    Metrics -.complement.-> UserFeedback
    UserFeedback --> Adjust
    
    Note[Automated metrics provide<br/>baseline quality assessment;<br/>user feedback captures<br/>real-world satisfaction]
```

The `FaithfulnessEvaluator` and `RelevancyEvaluator` from LlamaIndex provide automated quality assessment that complements user feedback. Initial system configuration should use these evaluators to establish baseline performance before enabling feedback-driven adjustments.

**Sources:** [all_rag_techniques/choose_chunk_size.ipynb:109-141](), [all_rag_techniques/choose_chunk_size.ipynb:159-212]()

## Production Considerations

### Scalability

For production deployments, several enhancements are necessary:

1. **Distributed feedback storage**: Replace JSON file with a database (PostgreSQL, MongoDB) to support concurrent writes and efficient queries
2. **Batch processing**: Accumulate feedback and apply updates in batches rather than per-query
3. **Feedback decay**: Weight recent feedback more heavily than older feedback to adapt to changing needs
4. **A/B testing**: Maintain control and treatment groups to validate that feedback actually improves performance
5. **Caching**: Store adjusted document scores to avoid re-computing relevance for every query

### Privacy and Security

Feedback systems must handle sensitive information:

- **PII removal**: Strip personally identifiable information from stored feedback
- **Access control**: Restrict who can view feedback data, especially comments
- **Consent**: Obtain explicit user consent before storing their feedback
- **Retention policies**: Define how long feedback is kept and when it's deleted

### Monitoring

Track these metrics to ensure the feedback loop functions correctly:

- **Feedback volume**: Number of feedback entries collected per time period
- **Feedback quality distribution**: Histogram of relevance and quality scores
- **Score adjustment frequency**: How often documents have their scores adjusted
- **Index update success rate**: Whether fine-tuning operations complete successfully
- **Response quality trend**: Whether average feedback scores improve over time

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:1-74]()

## Summary

Iterative and Feedback-Driven RAG transforms static retrieval systems into adaptive learning systems. By collecting user feedback, adjusting document relevance scores, and periodically fine-tuning the vectorstore, these systems continuously improve their ability to retrieve relevant information and generate high-quality responses.

The implementation requires careful consideration of feedback collection mechanisms, storage strategies, and update frequencies. When properly designed, feedback-driven RAG systems deliver superior performance in domains where accuracy and user satisfaction are paramount, with the added benefit of adapting to changing user needs without manual retraining.

**Sources:** [all_rag_techniques/retrieval_with_feedback_loop.ipynb:1-74](), [all_rag_techniques/retrieval_with_feedback_loop.ipynb:186-413]()

---

