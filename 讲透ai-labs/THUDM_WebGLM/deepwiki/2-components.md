<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/WebGLM · page 2 Components · fetched 2026-11-19 -->

# Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model/modeling_webglm.py](model/modeling_webglm.py)

</details>



This page provides an overview of the main components that make up the WebGLM system. WebGLM is composed of three core components that work together to provide web-enhanced question answering functionality. For installation instructions, see [Installation and Setup](#1.2). For information about training these components, see [Training](#4).

## System Components Overview

WebGLM integrates three primary components to transform user questions into factual, web-enhanced answers:

```mermaid
graph TD
    User([User]) -->|"Question"| WebGLM["WebGLM System"]
    
    subgraph WebGLM
        Retriever["LLM-augmented Retriever<br>ReferenceRetiever class"]
        Generator["Bootstrapped Generator<br>AutoModelForSeq2SeqLM model"]
        Scorer["Human Preference-aware<br>Scorer"]
    end
    
    Retriever -->|"Web References"| Generator
    Generator -->|"Generated Response"| Scorer
    Scorer -->|"Quality Score"| WebGLM
    
    WebGLM -->|"Answer with References"| User
    
    WebAPI["Search Engines<br>(SerpAPI/Bing)"] -->|"Search Results"| Retriever
```

**Component Architecture Summary:**

| Component | Primary Function | Implementation | Key Features |
|-----------|------------------|----------------|--------------|
| **Retriever** | Finds relevant web content | `ReferenceRetiever` class | Search, fetch, extract, and filter web content |
| **Generator** | Creates human-like answers | GLM model with seq2seq generation | Uses retrieved references to generate responses |
| **Scorer** | Evaluates answer quality | Human preference model | Ensures answers meet quality standards |

The components form a pipeline with each component feeding into the next, orchestrated by the main `WebGLM` class.

Sources: [README.md:50-58](), [model/modeling_webglm.py:5-52]()

## Component Integration

The integration of these components is handled by the `WebGLM` class, which serves as the main interface for the system:

```mermaid
classDiagram
    class WebGLM {
        -ref_retriever: ReferenceRetiever
        -tokenizer: AutoTokenizer
        -model: AutoModelForSeq2SeqLM
        +query(question): dict
        +stream_query(question): generator
    }
    
    class ReferenceRetiever {
        +query(question): list
    }
    
    WebGLM --> ReferenceRetiever: uses
    WebGLM --> "AutoModelForSeq2SeqLM": uses
    WebGLM --> "AutoTokenizer": uses
```

The `WebGLM` class initializes and connects all components, providing methods for both standard and streaming queries. When a query is made:

1. The question is passed to the Retriever to get relevant references
2. References are formatted into a prompt with the question
3. The prompt is tokenized and passed to the Generator model
4. The model generates a response based on the prompt
5. The response is extracted and returned to the user

Sources: [model/modeling_webglm.py:5-52]()

## Retriever Component

The Retriever component is responsible for finding and processing relevant web content for a given question. It's implemented as the `ReferenceRetiever` class and consists of four main subcomponents:

```mermaid
graph TD
    Question[/"User Question"/] --> ReferenceRetriever

    subgraph "ReferenceRetriever"
        Searcher["Searcher<br>(SerpAPI or Bing)"] 
        Fetcher["Fetcher<br>(Web Content Retrieval)"]
        Extractor["Extractor<br>(Text Extraction)"]
        Filter["ReferenceFilter<br>(Relevance Scoring)"]
    end
    
    Searcher -->|"URLs"| Fetcher
    Fetcher -->|"HTML Content"| Extractor
    Extractor -->|"Text Paragraphs"| Filter
    
    Filter -->|"Relevant References"| Result[/"Filtered References"/]
    
    ContrieverScorer["ContrieverScorer<br>(Vector Embeddings)"] --> Filter
```

**Retriever Subcomponents:**

| Subcomponent | Function | 
|--------------|----------|
| **Searcher** | Queries search engines (SerpAPI or Bing) to find relevant URLs |
| **Fetcher** | Retrieves HTML content from the identified URLs |
| **Extractor** | Parses HTML to extract meaningful text content |
| **Filter** | Scores and ranks extracted content by relevance to the question |

The Retriever returns a list of reference objects that include the source text, URL, and other metadata, which are then used by the Generator to create answers.

Sources: [README.md:56](), [model/modeling_webglm.py:1-8]()

## Generator Component

The Generator component transforms the user's question and the retrieved references into a comprehensive answer. It's implemented using a pre-trained GLM (General Language Model) with a seq2seq architecture:

```mermaid
graph LR
    References[/"Retrieved References"/] --> Prompt["Prompt Constructor"]
    Question[/"User Question"/] --> Prompt
    
    Prompt -->|"Formatted Prompt"| Tokenizer["AutoTokenizer"]
    Tokenizer -->|"Tokenized Input"| Model["GLM Model<br>(AutoModelForSeq2SeqLM)"]
    
    Model -->|"Generated Tokens"| Decoder["Response Decoder"]
    Decoder -->|"Extracted Answer"| Answer[/"Final Answer"/]
```

The Generator works by:

1. Constructing a prompt that includes the retrieved references and the original question
2. Tokenizing the prompt using the appropriate tokenizer
3. Feeding the tokenized prompt to the GLM model for generation
4. Decoding and extracting the generated answer from the model's output

The prompt structure follows this format:
```
Reference [1]: {reference_text_1}
Reference [2]: {reference_text_2}
...
Question: {question}
Answer: [gMASK]
```

The `[gMASK]` token is special to GLM models and indicates where generation should begin. The model generates text to complete the answer based on the provided context.

Sources: [model/modeling_webglm.py:16-30]()

## Scorer Component

The Scorer component evaluates the quality of generated responses based on human preferences. This ensures that the answers provided by WebGLM are not only factually accurate but also aligned with human expectations for clarity, relevance, and helpfulness.

```mermaid
graph LR
    GeneratedResponse[/"Generated Response"/] --> Scorer["Human Preference-aware Scorer"]
    Scorer --> QualityMetrics["Quality Metrics"]
    QualityMetrics --> FinalAnswer[/"Final Answer"/]
```

While the current implementation in the provided code doesn't explicitly show the scoring mechanism, the system architecture is designed to incorporate this component as part of the full WebGLM system. The Scorer would typically:

1. Analyze the generated response for quality factors
2. Compare the response against human preference models
3. Provide a quality score or feedback for the response
4. Potentially trigger refinement if quality thresholds aren't met

Sources: [README.md:58]()

## Query Processing Pipeline

The complete query processing pipeline integrates all components to handle a user question from start to finish:

```mermaid
sequenceDiagram
    participant User
    participant WebGLM
    participant Retriever as "ReferenceRetiever"
    participant Generator as "GLM Model"
    
    User->>WebGLM: query(question)
    WebGLM->>Retriever: query(question)
    
    Retriever->>Retriever: Search web
    Retriever->>Retriever: Fetch content
    Retriever->>Retriever: Extract text
    Retriever->>Retriever: Filter relevant content
    
    Retriever-->>WebGLM: references
    
    WebGLM->>WebGLM: Construct prompt with references
    WebGLM->>Generator: Generate response
    Generator-->>WebGLM: raw response
    
    WebGLM->>WebGLM: Extract answer
    
    WebGLM-->>User: final answer with references
```

The main `query` method in the `WebGLM` class orchestrates this entire process, making it simple to interact with the system through a clean API. The system also provides a `stream_query` method that yields partial results as they become available, enabling more interactive interfaces.

Sources: [model/modeling_webglm.py:16-52]()

## Model Loading and Initialization

The components are initialized and connected through the `load_model` function, which:

1. Resolves the paths to the WebGLM and Retriever checkpoints
2. Sets up environment variables (like the SerpAPI key)
3. Initializes the WebGLM class with all required components

```mermaid
graph TD
    Args[/"Command-line Arguments"/] --> LoadModel["load_model function"]
    
    subgraph "Model Initialization"
        WebGLMPath["WebGLM Checkpoint Path"]
        RetrieverPath["Retriever Checkpoint Path"]
        DeviceConfig["Device Configuration"]
        SearcherConfig["Searcher Configuration"]
    end
    
    LoadModel --> WebGLMPath
    LoadModel --> RetrieverPath
    LoadModel --> DeviceConfig
    LoadModel --> SearcherConfig
    
    WebGLMPath --> WebGLMInit["Initialize WebGLM"]
    RetrieverPath --> RetrieverInit["Initialize ReferenceRetiever"]
    DeviceConfig --> ModelPlacement["Place Models on Device"]
    SearcherConfig --> SearcherInit["Initialize Searcher"]
    
    RetrieverInit --> WebGLMInit
    ModelPlacement --> WebGLMInit
    SearcherInit --> RetrieverInit
    
    WebGLMInit --> LoadedModel[/"Loaded WebGLM System"/]
```

This initialization process ensures that all components are properly configured and ready to work together before any queries are processed.

Sources: [model/modeling_webglm.py:55-69]()

## Summary

The WebGLM system integrates three main components - Retriever, Generator, and Scorer - to provide web-enhanced question answering. Each component plays a crucial role in the pipeline:

1. The **Retriever** finds and processes relevant web content
2. The **Generator** creates human-like answers using retrieved references
3. The **Scorer** ensures answer quality based on human preferences

These components are orchestrated by the `WebGLM` class, which provides a clean interface for querying the system. The modular architecture allows for independent improvement of each component, contributing to the system's overall effectiveness and flexibility.

For information on how to use these components through the system's interfaces, see [Usage](#3). For details on training these components, see [Training](#4).

Sources: [README.md:48-58](), [model/modeling_webglm.py:5-69]()

---

