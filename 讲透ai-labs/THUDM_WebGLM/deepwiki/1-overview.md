<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/WebGLM · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)

</details>



This document provides a comprehensive introduction to WebGLM, a web-enhanced question answering system that integrates web search capabilities with pre-trained language models to deliver factual and accurate answers to user queries. This overview explains the purpose, architecture, and key components of the WebGLM system.

For detailed information about installation and setup instructions, see [Installation and Setup](#1.2).

## What is WebGLM?

WebGLM (Web-enhanced General Language Model) is an efficient question answering system designed to combine the knowledge of large language models with real-time information retrieved from the web. It addresses the limitations of traditional language models by incorporating up-to-date web content into the response generation process.

The system aims to provide accurate, factual answers while maintaining the natural language capabilities of large language models, making it suitable for real-world applications where information currency and accuracy are crucial.

```mermaid
graph TD
    subgraph "WebGLM System"
        User(["User"]) -- "Question" --> WebGLM
        WebGLM -- "Answer" --> User
        
        WebGLM -.- Retriever["LLM-augmented Retriever"]
        WebGLM -.- Generator["Bootstrapped Generator"]
        WebGLM -.- Scorer["Human Preference-aware Scorer"]
    
        Retriever -- "Web Content" --> Generator
        Generator -- "Generated Response" --> Scorer
        Scorer -- "Quality Score" --> WebGLM
        
        Retriever -- "Queries" --> Web["Web/Search APIs"]
        Web -- "Results" --> Retriever
    end
```

Sources: [README.md:48-59](). [README.md:26-47]()

## Key Features

WebGLM incorporates three main components that work together to deliver enhanced question answering capabilities:

1. **LLM-augmented Retriever**: Enhances the retrieval of relevant web content to better support accurate answers. This component searches the web for information, fetches content, extracts relevant text, and filters it based on relevance to the query.

2. **Bootstrapped Generator**: Produces human-like responses to questions by leveraging the power of GLM (General Language Model). This component takes the retrieved web content and generates coherent and informative answers.

3. **Human Preference-aware Scorer**: Evaluates the quality of generated responses by prioritizing human preferences, ensuring that the system delivers useful and engaging content.

```mermaid
graph LR
    subgraph "Question Answering Process"
        Question["User Question"] --> Retriever["ReferenceRetriever"]
        Retriever --> References["Filtered References"]
        References --> Generator["WebGLM Generator"]
        Generator --> Response["Generated Response"]
        Response --> Scorer["Human Preference Scorer"]
        Scorer --> FinalAnswer["Final Answer"]
    end
```

Sources: [README.md:54-58]()

## System Architecture

WebGLM follows a pipeline architecture that processes user questions through several stages to produce informed answers. The system integrates with external search engines (SerpAPI or Bing) to retrieve relevant web content.

```mermaid
graph TD
    subgraph "WebGLM Architecture"
        User(["User"]) --> Interface["User Interfaces"]
        
        subgraph "Interfaces"
            CLI["Command Line Interface<br>cli_demo.py"]
            Web["Web Service<br>web_demo.py"]
            Interface --> CLI
            Interface --> Web
        end
        
        Interface --> Core["WebGLM Core"]
        
        subgraph "Core Components"
            RetrieverComp["ReferenceRetriever"]
            GeneratorComp["WebGLM Generator"]
            ScorerComp["Response Scorer"]
            
            Core --> RetrieverComp
            RetrieverComp --> GeneratorComp
            GeneratorComp --> ScorerComp
            ScorerComp --> Core
        end
        
        Core --> Interface
        Interface --> User
        
        subgraph "External Services"
            SearchAPI["Search Engines<br>(SerpAPI/Bing)"]
            WebContent["Web Content"]
            
            RetrieverComp <--> SearchAPI
            RetrieverComp <--> WebContent
        end
    end
```

Sources: [README.md:48-53]()

## Retrieval System

The retrieval component is a critical part of WebGLM that enables the system to find and process relevant web content for answering user questions.

```mermaid
graph TD
    subgraph "Retrieval Process"
        Question["User Question"] --> Searcher
        
        subgraph "ReferenceRetriever"
            Searcher["Searcher<br>(SerpAPI/Bing)"]
            Fetcher["Fetcher"]
            Extractor["Extractor"]
            Filter["ReferenceFilter"]
            
            Searcher -- "URLs" --> Fetcher
            Fetcher -- "HTML Content" --> Extractor
            Extractor -- "Text Paragraphs" --> Filter
            ContrieverScorer["ContrieverScorer"] --> Filter
        end
        
        Filter --> References["Filtered References"]
        References --> Generator["WebGLM Generator"]
    end
```

The retrieval process consists of four main steps:

1. **Searching**: Uses external search engines (SerpAPI or Bing) to find relevant URLs based on the user's question.
2. **Fetching**: Retrieves the HTML content from the identified URLs.
3. **Extracting**: Processes the HTML content to extract useful text information.
4. **Filtering**: Evaluates and ranks the extracted text based on its relevance to the original question.

Sources: [README.md:90-111]()

## Usage Options

WebGLM provides two primary interfaces for interaction:

1. **Command Line Interface**: Allows users to interact with WebGLM through a terminal using `cli_demo.py`.
2. **Web Service**: Provides a web-based interface through `web_demo.py` for a more user-friendly experience.

Both interfaces support configurable options, including:
- Choice of model size (WebGLM-2B or WebGLM-10B)
- Search engine selection (SerpAPI or Bing)

```mermaid
sequenceDiagram
    participant User
    participant Interface
    participant WebGLM
    participant Retriever
    participant Web
    participant Generator
    participant Scorer
    
    User->>Interface: Enter question
    Interface->>WebGLM: Process question
    WebGLM->>Retriever: Request references
    Retriever->>Web: Search for information
    Web-->>Retriever: Return search results
    Retriever->>Retriever: Fetch, extract, and filter content
    Retriever-->>WebGLM: Provide relevant references
    WebGLM->>Generator: Create response with references
    Generator-->>WebGLM: Return generated response
    WebGLM->>Scorer: Evaluate response quality
    Scorer-->>WebGLM: Return quality score
    WebGLM-->>Interface: Deliver final answer
    Interface-->>User: Display answer
```

Sources: [README.md:112-150]()

## Model Variants

WebGLM is available in two primary model sizes:

| Model       | Parameters | Description                                       | Hugging Face Repository   |
|-------------|------------|---------------------------------------------------|---------------------------|
| WebGLM-2B   | 2 billion  | Smaller model with faster inference               | THUDM/WebGLM-2B           |
| WebGLM-10B  | 10 billion | Larger model with enhanced capabilities           | THUDM/WebGLM              |

Both models utilize the GLM architecture and are trained on the WebGLM-QA dataset, but provide different trade-offs between performance and resource requirements.

Sources: [README.md:3](), [README.md:124-150]()

## Training Components

WebGLM supports training for both the retriever and generator components:

1. **Retriever Training**: Uses contrastive learning to train the reference retrieval model to better match questions with relevant web content.

2. **Generator Training**: Utilizes sequence-to-sequence training on the WebGLM-QA dataset to fine-tune the GLM model for web-enhanced question answering.

```mermaid
graph TD
    subgraph "Training Architecture"
        subgraph "Retriever Training"
            RetData["Retriever Training Data"] --> TrainRetriever["train_retriever.py"]
            TrainRetriever --> ContrieverModel["ContrieverScorer Model"]
        end
        
        subgraph "Generator Training"
            GenData["WebGLM-QA Dataset"] --> TrainGenerator["GLM seq2seq Training"]
            TrainGenerator --> WebGLMModel["WebGLM Models (2B/10B)"]
        end
    end
```

Sources: [README.md:152-186]()

## System Evaluation

WebGLM has been evaluated on standard question answering benchmarks including:
- TriviaQA
- WebQuestions
- NQ Open

These evaluations demonstrate the system's ability to provide accurate answers by leveraging both the language model's knowledge and web-retrieved information.

Sources: [README.md:188-196]()

---

