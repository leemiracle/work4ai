# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model/modeling_webglm.py](model/modeling_webglm.py)
- [model/retriever/__init__.py](model/retriever/__init__.py)

</details>



This document provides a technical overview of the WebGLM architecture, detailing how its components interact to create a web-enhanced question-answering system. The architecture integrates web search capabilities with a pre-trained language model to provide factual and accurate answers.

For information about installation and setup, see [Installation and Setup](#1.2). For details about individual components, see [Components](#2).

## System Overview

WebGLM is built upon three main components that work together in a pipeline:

1. **LLM-augmented Retriever**: Retrieves relevant information from the web
2. **Bootstrapped Generator**: Generates responses based on retrieved information 
3. **Human Preference-aware Scorer**: Evaluates response quality based on human preferences

### High-Level System Architecture

```mermaid
graph TD
    User([User]) --> |"question"| WebGLMSystem["WebGLM System"]
    WebGLMSystem --> |"answer + references"| User
    
    subgraph "WebGLM Components"
        Retriever["ReferenceRetriever"]
        Generator["AutoModelForSeq2SeqLM (GLM)"]
        Scorer["Quality Evaluation"]
    end
    
    Retriever --> |"references"| Generator
    Generator --> |"generated response"| Scorer
    Scorer --> |"quality score"| WebGLMSystem
```

Sources: [README.md:48-59](), [model/modeling_webglm.py:5-15]()

## WebGLM Class Structure

The core implementation is in the `WebGLM` class which integrates all components and handles user queries.

```mermaid
classDiagram
    class WebGLM {
        -ref_retriever: ReferenceRetriever
        -tokenizer: AutoTokenizer
        -model: AutoModelForSeq2SeqLM
        -device
        +__init__(webglm_ckpt_path, retriever_ckpt_path, device, filter_max_batch_size, searcher_name)
        +query(question): Dict
        +stream_query(question): Generator
    }
```

Sources: [model/modeling_webglm.py:5-52]()

### Query Process Flow

When a user submits a question, the system follows this process:

```mermaid
sequenceDiagram
    participant User
    participant WebGLM
    participant ReferenceRetriever
    participant GLMModel
    
    User->>WebGLM: query(question)
    WebGLM->>ReferenceRetriever: query(question)
    ReferenceRetriever-->>WebGLM: references
    
    WebGLM->>WebGLM: construct prompt with references
    WebGLM->>GLMModel: generate(prompt)
    GLMModel-->>WebGLM: model outputs
    WebGLM->>WebGLM: extract answer using regex
    
    WebGLM-->>User: {answer, references}
```

Sources: [model/modeling_webglm.py:16-32]()

## Retrieval Architecture

The retrieval component is implemented through the `ReferenceRetriever` class, which coordinates a multi-step process to find relevant information on the web.

```mermaid
graph TD
    QuestionInput[/"question: str"/] --> RetrieverQuery["ReferenceRetriever.query()"]
    
    subgraph "Reference Retrieval Pipeline"
        SearchStep["searcher.search()"] 
        FetchStep["fetcher.fetch()"]
        ExtractStep["extractor.extract_by_html2text()"]
        FilterStep["filter.produce_references()"]
    end
    
    RetrieverQuery --> SearchStep
    SearchStep --> |"urls: List[str]"| FetchStep
    FetchStep --> |"html_content: Dict"| ExtractStep
    ExtractStep --> |"data_list: List[Dict]"| FilterStep
    
    FilterStep --> |"relevant_references: List[Dict]"| Result[/"Return references"/]
```

Sources: [model/retriever/__init__.py:9-50]()

### ReferenceRetriever Component Structure

```mermaid
classDiagram
    class ReferenceRetriever {
        -searcher: Searcher
        -fetcher: Fetcher
        -extractor: Extractor
        -filter: ReferenceFilter
        +__init__(retriever_ckpt_path, device, filter_max_batch_size, searcher)
        +query(question): List~Dict~
    }
    
    class Searcher {
        <<interface>>
        +search(query): List~SearchResult~
    }
    
    class Fetcher {
        +fetch(urls): Dict~str, str~
    }
    
    class Extractor {
        +extract_by_html2text(html): List~str~
    }
    
    class ReferenceFilter {
        +produce_references(question, data_list, count): List~Dict~
    }
    
    ReferenceRetriever --> Searcher: creates
    ReferenceRetriever --> Fetcher: creates
    ReferenceRetriever --> Extractor: creates
    ReferenceRetriever --> ReferenceFilter: creates
```

Sources: [model/retriever/__init__.py:9-15]()

The retriever pipeline follows these steps:
1. **Searching**: Uses search engines to find relevant web pages
2. **Fetching**: Downloads content from the discovered URLs
3. **Extracting**: Processes HTML to extract meaningful text
4. **Filtering**: Scores and selects the most relevant content

## Generation Architecture

The generation process uses the GLM model to create responses based on retrieved references.

```mermaid
graph TD
    ReferencesInput[/"references: List[Dict]"/] --> PromptConstruction["Construct prompt with references"]
    QuestionInput[/"question: str"/] --> PromptConstruction
    
    PromptConstruction --> |"prompt: str"| Tokenize["tokenizer()"]
    Tokenize --> |"inputs"| BuildInputs["tokenizer.build_inputs_for_generation()"]
    BuildInputs --> |"processed_inputs"| Generate["model.generate()"]
    Generate --> |"outputs"| Decode["tokenizer.decode()"]
    Decode --> |"text"| ExtractAnswer["re.findall()"]
    
    ExtractAnswer --> |"answer: str"| Result[/"Return answer"/]
```

Sources: [model/modeling_webglm.py:16-32]()

The prompt construction follows a specific format:
```
Reference [1]: {text from first reference}\
Reference [2]: {text from second reference}\
...
Question: {user question}\
Answer: [gMASK]
```

The model generates text to replace `[gMASK]`, and the system extracts the answer using regex pattern matching.

## Search Component Architecture

WebGLM supports multiple search engines through a modular architecture using the factory pattern.

```mermaid
classDiagram
    class SearcherInterface {
        <<interface>>
        +search(query): List~SearchResult~
    }
    
    class SerpAPISearcher {
        -SERPAPI_KEY: String
        +search(query): List~SearchResult~
    }
    
    class BingSearcher {
        +search(query): List~SearchResult~
    }
    
    class create_searcher {
        <<function>>
        +create_searcher(searcher_name): Searcher
    }
    
    SearcherInterface <|.. SerpAPISearcher
    SearcherInterface <|.. BingSearcher
    create_searcher --> SearcherInterface: creates
```

Sources: [model/retriever/__init__.py:2](), [README.md:61-62](), [README.md:97-101]()

## Model Loading and Initialization

The `load_model()` function handles the initialization of the WebGLM system:

```mermaid
graph TD
    ArgsInput[/"args"/] --> LoadModel["load_model()"]
    
    subgraph "Initialization Process"
        GetWebGLMCkpt["Get webglm_ckpt_path"] 
        GetRetrieverCkpt["Get retriever_ckpt_path"]
        SetSerpAPIKey["Set SERPAPI_KEY env var"]
        CreateWebGLM["Initialize WebGLM instance"]
    end
    
    LoadModel --> GetWebGLMCkpt
    LoadModel --> GetRetrieverCkpt
    LoadModel --> SetSerpAPIKey
    GetWebGLMCkpt --> CreateWebGLM
    GetRetrieverCkpt --> CreateWebGLM
    SetSerpAPIKey --> CreateWebGLM
    
    CreateWebGLM --> WebGLMInstance["WebGLM instance"]
```

Sources: [model/modeling_webglm.py:55-69]()

## Integration of Components

The WebGLM architecture follows a modular design that allows for easy replacement or improvement of individual components. The main workflow integrates:

1. The retriever component to gather relevant information
2. The GLM language model to generate responses based on this information
3. Quality evaluation to ensure responses meet user expectations

This architecture allows WebGLM to provide factual, up-to-date answers by combining the strengths of web search with the natural language capabilities of large language models.

Sources: [model/modeling_webglm.py:5-32](), [model/retriever/__init__.py:9-50]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)

</details>



This document guides you through the installation and setup process for WebGLM, providing step-by-step instructions for preparing your environment, configuring dependencies, and setting up necessary components to run the system.

For information about the WebGLM architecture and its components, see [Architecture](#1.1). For usage instructions after installation, see [Command Line Interface](#3.1) and [Web Service](#3.2).

## System Requirements

WebGLM has the following system requirements:

- Python 3.8 or higher
- Sufficient disk space for model weights
- For WebGLM-10B: NVIDIA GPU with at least 16GB VRAM (recommended)
- For WebGLM-2B: NVIDIA GPU with at least 8GB VRAM

```mermaid
graph TD
    subgraph "WebGLM Installation Components"
        direction TB
        coderepo["Code Repository<br>github.com/THUDM/WebGLM"]
        env["Python Environment<br>requirements.txt"]
        node["Node.js<br>Required for Web Processing"]
        playwright["Playwright<br>Browser Automation"]
        serpapi["SerpAPI Key<br>For Web Search"]
        bing["Bing Search<br>Alternative to SerpAPI"]
        retriever["Retriever Checkpoint<br>ModelScope"]
        vars["Environment Variables<br>WEBGLM_RETRIEVER_CKPT, SERPAPI_KEY"]
    end

    user([User]) --> coderepo
    coderepo --> env
    coderepo --> node
    node --> playwright
    user --> serpapi
    user --> bing
    coderepo --> retriever
    serpapi --> vars
    retriever --> vars
    
    env --> ready["Ready to Run WebGLM"]
    playwright --> ready
    vars --> ready
```

Sources: [README.md:65-71](), [README.md:72-85](), [README.md:89-102]()

## 1. Prepare Code and Environment

### Clone the Repository

First, clone the WebGLM repository from GitHub:

```bash
git clone https://github.com/THUDM/WebGLM.git
cd WebGLM
```

### Install Python Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```

### Install Node.js

WebGLM uses Node.js for web processing:

```bash
apt install nodejs # For Ubuntu
# For other operating systems, download from https://nodejs.org
```

### Setup Playwright for Browser Automation

Playwright is used for web content fetching and extraction:

```bash
playwright install
```

This command installs browser binaries required by Playwright. If browser environments are not installed on your host, Playwright will provide instructions on first execution.

Sources: [README.md:68-85]()

## 2. Configure Search Engine

WebGLM supports two search engines: SerpAPI and Bing. You must configure at least one of them.

### Option 1: SerpAPI (Default)

1. Get a SerpAPI key from [https://serpapi.com/](https://serpapi.com/)
2. Set the environment variable:
   ```bash
   export SERPAPI_KEY="YOUR_API_KEY"
   ```

### Option 2: Bing Search

Alternatively, you can use Bing search with the local browser environment (no API key required):

- Simply add `--searcher bing` when running WebGLM (see [Running WebGLM](#5-running-webglm) section).

```mermaid
flowchart TD
    subgraph "WebGLM Search Configuration"
        direction LR
        question["User Question"] --> searcher["Searcher Interface<br>webglm/retrieval/searcher.py"]
        
        searcher --> |"--searcher serpapi"| serpapi["SerpAPISearcher<br>Uses SerpAPI API"]
        searcher --> |"--searcher bing"| bing["BingSearcher<br>Uses Playwright"]
        
        serpapi --> |"SERPAPI_KEY required"| serpResults["Search Results"]
        bing --> |"No API key needed"| bingResults["Search Results"]
        
        serpResults --> searchResults["SearchResult objects"]
        bingResults --> searchResults
        
        searchResults --> fetcher["Fetcher Component<br>For Content Retrieval"]
    end
```

Sources: [README.md:89-100]()

## 3. Download Retriever Checkpoint

The retriever component requires a pre-trained checkpoint:

```bash
python download.py retriever-pretrained-checkpoint
```

This command downloads the checkpoint from ModelScope to `./download/retriever-pretrained-checkpoint` by default. You can specify a different path using the `--save` option:

```bash
python download.py retriever-pretrained-checkpoint --save YOUR_PREFERRED_PATH
```

Sources: [README.md:101-109]()

## 4. Set Environment Variables

Before running WebGLM, you need to set the environment variable for the retriever checkpoint:

```bash
export WEBGLM_RETRIEVER_CKPT=./download/retriever-pretrained-checkpoint
```

If you downloaded the checkpoint to a different location, adjust the path accordingly.

Sources: [README.md:118-121]()

## 5. Running WebGLM

WebGLM provides two interfaces: Command Line Interface (CLI) and Web Service.

### Command Line Interface

To run WebGLM using the CLI with the default WebGLM-10B model:

```bash
python cli_demo.py
```

To use the smaller WebGLM-2B model:

```bash
python cli_demo.py -w THUDM/WebGLM-2B
```

To use Bing search instead of SerpAPI:

```bash
python cli_demo.py --searcher bing
```

or with WebGLM-2B:

```bash
python cli_demo.py -w THUDM/WebGLM-2B --searcher bing
```

### Web Service

To run WebGLM as a web service, use `web_demo.py` with the same arguments as `cli_demo.py`:

```bash
python web_demo.py
```

For WebGLM-2B with Bing search:

```bash
python web_demo.py -w THUDM/WebGLM-2B --searcher bing
```

```mermaid
sequenceDiagram
    participant User
    participant Setup as "Setup Process"
    participant Components as "WebGLM Components"
    participant Runtime as "Runtime Options"
    
    User->>Setup: Clone Repository
    User->>Setup: Install Python Requirements
    User->>Setup: Install Node.js
    User->>Setup: Setup Playwright
    
    User->>Setup: Configure Search (SerpAPI/Bing)
    User->>Setup: Download Retriever Checkpoint
    User->>Setup: Set Environment Variables
    
    Setup->>Components: Prepare Retriever
    Setup->>Components: Prepare Generator
    Setup->>Components: Prepare Search
    
    User->>Runtime: Choose Interface (CLI/Web)
    User->>Runtime: Choose Model Size (2B/10B)
    User->>Runtime: Choose Search Engine
    
    Runtime->>User: WebGLM Ready
```

Sources: [README.md:124-150]()

## 6. Troubleshooting

### Common Installation Issues

| Issue | Solution |
|-------|----------|
| Missing SERPAPI_KEY | Set the environment variable: `export SERPAPI_KEY="YOUR_KEY"` or use Bing search with `--searcher bing` |
| Playwright browser installation fails | Run `playwright install-deps` to install system dependencies required by browsers |
| Out of memory errors when loading model | Use WebGLM-2B instead of WebGLM-10B, or try running on a machine with more VRAM |
| Slow response times | Check your internet connection as web search and content retrieval depend on network speed |

### Environment Variable Issues

If you encounter errors related to the retriever checkpoint not being found, ensure the `WEBGLM_RETRIEVER_CKPT` environment variable is correctly set:

```bash
# Check if variable is set
echo $WEBGLM_RETRIEVER_CKPT

# If not set or incorrectly set, set it again
export WEBGLM_RETRIEVER_CKPT=./download/retriever-pretrained-checkpoint
```

Sources: [README.md:118-121]()

## 7. Next Steps

After successfully installing and setting up WebGLM, refer to these wiki pages for further information:

- [Command Line Interface](#3.1) - How to use WebGLM through the command line
- [Web Service](#3.2) - How to interact with WebGLM as a web service
- [Components](#2) - Detailed information about the system components
- [Training](#4) - How to train your own WebGLM models

Sources: [README.md:33-46]()

---

# Page: Components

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

# Page: Retriever

# Retriever

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model/retriever/__init__.py](model/retriever/__init__.py)

</details>



The Retriever is a core component of the WebGLM system responsible for finding and processing relevant web content to answer user questions. It serves as the information gathering layer that powers WebGLM's ability to provide factual, up-to-date answers. This page explains the Retriever's architecture, components, and functioning within the larger WebGLM system.

For information about the other main components, see [Generator](#2.2) and [Scorer](#2.3). For more detailed explanations of the Retriever's subcomponents, see [Searching](#2.1.1), [Fetching](#2.1.2), [Extracting](#2.1.3), and [Filtering](#2.1.4).

## Overview

The Retriever component is implemented as the `ReferenceRetriever` class, which orchestrates the process of searching the web, fetching content, extracting text, and filtering relevant information. Its primary goal is to provide high-quality reference materials that the Generator can use to produce accurate answers.

```mermaid
graph TD
    Question["User Question"] --> ReferenceRetriever

    subgraph "ReferenceRetriever Class"
        Searcher["Searcher<br>(SerpAPI/Bing)"] 
        Fetcher["Fetcher"]
        Extractor["Extractor"]
        Filter["ReferenceFilter"]
    end
    
    ReferenceRetriever --> Searcher
    Searcher --> |"URLs, Titles"| Fetcher
    Fetcher --> |"HTML Content"| Extractor
    Extractor --> |"Text Paragraphs"| Filter
    Filter --> |"Filtered References"| Result["Relevant References"]
```

Sources: [model/retriever/__init__.py:9-15]()

## Architecture

The Retriever uses a pipeline architecture with four main components executed in sequence. Each component transforms the data and passes it to the next stage, gradually refining raw search results into relevant reference material.

```mermaid
classDiagram
    class ReferenceRetriever {
        +searcher
        +fetcher
        +extractor
        +filter
        +query(question) List~Dict~
    }
    
    class SearcherInterface {
        <<interface>>
        +search(query) List~SearchResult~
    }
    
    class Fetcher {
        +fetch(urls) Dict
    }
    
    class Extractor {
        +extract_by_html2text(html) List~String~
    }
    
    class ReferenceFilter {
        +produce_references(question, data_list, num_refs) List~Dict~
    }
    
    ReferenceRetriever --> SearcherInterface : uses
    ReferenceRetriever --> Fetcher : uses
    ReferenceRetriever --> Extractor : uses
    ReferenceRetriever --> ReferenceFilter : uses
```

Sources: [model/retriever/__init__.py:9-15]()

## Key Components

The Retriever consists of four main components:

1. **Searcher**: Interfaces with external search engines (SerpAPI or Bing) to find web pages relevant to the user's question
2. **Fetcher**: Retrieves the HTML content from the URLs provided by the Searcher
3. **Extractor**: Processes HTML content to extract meaningful text paragraphs
4. **ReferenceFilter**: Evaluates and ranks the extracted text based on relevance to the original question

### Component Initialization

The `ReferenceRetriever` class initializes these components during instantiation:

```python
def __init__(self, retriever_ckpt_path, device=None, filter_max_batch_size=400, searcher="serpapi") -> None:
    self.searcher = create_searcher(searcher)
    self.fetcher = Fetcher()
    self.extractor = Extractor()
    self.filter = ReferenceFilter(retriever_ckpt_path, device, filter_max_batch_size)
```

Sources: [model/retriever/__init__.py:10-14]()

## Retrieval Process

The retrieval process is encapsulated in the `query` method of the `ReferenceRetriever` class, which handles the entire pipeline from search to filtered references.

```mermaid
sequenceDiagram
    participant User
    participant ReferenceRetriever
    participant Searcher
    participant Fetcher
    participant Extractor
    participant ReferenceFilter
    
    User->>ReferenceRetriever: query(question)
    ReferenceRetriever->>Searcher: search(question)
    Searcher-->>ReferenceRetriever: search_results (URLs & titles)
    
    ReferenceRetriever->>Fetcher: fetch(urls)
    Fetcher-->>ReferenceRetriever: HTML content
    
    ReferenceRetriever->>Extractor: extract_by_html2text(html)
    Extractor-->>ReferenceRetriever: text paragraphs
    
    ReferenceRetriever->>ReferenceFilter: produce_references(question, data_list, 5)
    ReferenceFilter-->>ReferenceRetriever: filtered references
    
    ReferenceRetriever-->>User: relevant references
```

Sources: [model/retriever/__init__.py:16-50]()

### Process Steps

1. **Search**: The Retriever begins by using the Searcher to find relevant URLs based on the user's question
   ```python
   search_results = self.searcher.search(question)
   urls = [result.url for result in search_results]
   titles = {result.url: result.title for result in search_results}
   ```

2. **Fetch**: It then fetches HTML content from the retrieved URLs
   ```python
   fetch_results = self.fetcher.fetch(urls)
   ```

3. **Extract**: Text is extracted from the HTML content
   ```python
   extract_results = self.extractor.extract_by_html2text(fetch_results[url])
   ```

4. **Filter**: Finally, the extracted text is filtered and ranked for relevance
   ```python
   return self.filter.produce_references(question, data_list, 5)
   ```

Sources: [model/retriever/__init__.py:16-50]()

## Data Structure

Throughout the retrieval process, the Retriever transforms data through several formats:

| Stage | Input | Output |
|-------|-------|--------|
| Search | Question string | List of SearchResult objects (with URL, title, snippet) |
| Fetch | List of URLs | Dictionary mapping URLs to HTML content |
| Extract | HTML content | List of text paragraphs |
| Filter | Question and list of paragraphs | List of most relevant references |

The final output from the Retriever is a list of dictionaries, each containing:
- `url`: The source URL
- `title`: The title of the webpage
- `text`: The relevant paragraph of text

Sources: [model/retriever/__init__.py:35-43]()

## Checkpoint Requirements

The Retriever requires a pre-trained checkpoint for the ReferenceFilter component. This checkpoint contains a ContrieverScorer model that uses vector embeddings to assess the relevance of text paragraphs to the question.

The checkpoint can be prepared using:
```bash
python download.py retriever-pretrained-checkpoint
export WEBGLM_RETRIEVER_CKPT=./download/retriever-pretrained-checkpoint
```

Sources: [README.md:102-120]()

## Error Handling

The Retriever includes basic error handling at each stage of the pipeline:

1. If no URLs are available after searching, it returns `None` with an error message
2. If fetching fails for all URLs, it returns `None` with an error message
3. If no paragraphs are extracted, it returns `None` with an error message

This ensures that the system gracefully handles cases where web content cannot be retrieved or processed.

Sources: [model/retriever/__init__.py:22-47]()

## Integration with WebGLM

The Retriever provides the foundation for WebGLM's fact-based answers. It supplies the Generator with relevant web content, which is then used to produce human-like responses. This integration enables WebGLM to provide up-to-date and factual information that may not be present in its trained parameters.

```mermaid
graph TD
    User([User]) -->|Question| WebGLM

    subgraph "WebGLM System"
        RR["ReferenceRetriever"]
        Gen["Generator"]
        Scr["Scorer"]
    end
    
    WebGLM -->|Question| RR
    RR -->|References| Gen
    Gen -->|Generated Response| Scr
    Scr -->|Scored Response| WebGLM
    WebGLM -->|Answer| User
```

Sources: [README.md:50-58]()

## Customization and Configuration

The Retriever can be customized in several ways:

1. **Search Engine**: You can choose between SerpAPI or Bing by specifying the `searcher` parameter
   ```python
   # Using SerpAPI (default)
   retriever = ReferenceRetriever(retriever_ckpt_path, searcher="serpapi")
   
   # Using Bing
   retriever = ReferenceRetriever(retriever_ckpt_path, searcher="bing")
   ```

2. **Device**: You can specify which device (CPU or GPU) to use for the ReferenceFilter component
   ```python
   # Using CPU
   retriever = ReferenceRetriever(retriever_ckpt_path, device="cpu")
   
   # Using specific GPU
   retriever = ReferenceRetriever(retriever_ckpt_path, device="cuda:0")
   ```

3. **Batch Size**: You can adjust the maximum batch size for the filter component to optimize memory usage and performance
   ```python
   retriever = ReferenceRetriever(retriever_ckpt_path, filter_max_batch_size=200)
   ```

Sources: [model/retriever/__init__.py:10-14]()

---

# Page: Searching

# Searching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/retriever/searching/__init__.py](model/retriever/searching/__init__.py)
- [model/retriever/searching/bing_search.py](model/retriever/searching/bing_search.py)
- [model/retriever/searching/searcher.py](model/retriever/searching/searcher.py)
- [model/retriever/searching/serpapi.py](model/retriever/searching/serpapi.py)

</details>



This page documents the searching functionality within WebGLM's retrieval system. Searching is the first step in the retrieval pipeline, responsible for finding relevant web content to answer user questions. It provides the URLs that will be processed in subsequent stages: [Fetching](#2.1.2), [Extracting](#2.1.3), and [Filtering](#2.1.4).

## Purpose and Scope

The search component provides a unified interface for interacting with different search engines to find information relevant to a user's query. It abstracts the differences between search providers and returns standardized search results that can be processed by the rest of the system.

## Architecture

The search functionality is built around an interface-based design pattern that allows for multiple search engine implementations:

```mermaid
classDiagram
    class SearcherInterface {
        <<interface>>
        +search(query): List~SearchResult~
    }
    
    class SearchResult {
        +title: String
        +url: String
        +snip: String
        +dump(): Dict
        +__str__(): String
    }
    
    class SerpAPISearcher {
        -SERPAPI_KEY: String
        +search(query): List~SearchResult~
    }
    
    class BingSearcher {
        +search(query): List~SearchResult~
    }
    
    SearcherInterface <|.. SerpAPISearcher
    SearcherInterface <|.. BingSearcher
    SerpAPISearcher --> SearchResult : creates
    BingSearcher --> SearchResult : creates
```

Sources: [model/retriever/searching/searcher.py:20-22](), [model/retriever/searching/serpapi.py:31-47](), [model/retriever/searching/bing_search.py:58-71]()

## Factory Pattern Implementation

WebGLM uses the factory pattern to create the appropriate searcher based on configuration:

```mermaid
flowchart TD
    A["Client Code"] -->|"create_searcher('serpapi')"| B["Factory"]
    A -->|"create_searcher('bing')"| B
    B -->|"name == 'serpapi'"| C["SerpAPISearcher"]
    B -->|"name == 'bing'"| D["BingSearcher"]
    C --> E["Return SearcherInterface instance"]
    D --> E
```

The factory function is defined in `__init__.py`:

Sources: [model/retriever/searching/__init__.py:5-11]()

## SearchResult Class

The `SearchResult` class encapsulates a search result with three main properties:

| Property | Description |
|----------|-------------|
| `title`  | The title of the search result |
| `url`    | The URL where the content can be found |
| `snip`   | A short snippet or excerpt from the content |

It also provides methods to convert the result to different formats:
- `dump()`: Returns a dictionary representation
- `__str__()`: Returns a JSON string representation

Sources: [model/retriever/searching/searcher.py:4-18]()

## Supported Search Engines

### SerpAPI (Google)

SerpAPI provides access to Google search results through a REST API:

```mermaid
flowchart TD
    A["Query"] --> B["SerpAPISearcher.search()"]
    B --> C["serp_api(query, API_KEY)"]
    C --> D["HTTP GET to serpapi.com/search"]
    D --> E["Parse JSON response"]
    E --> F["Extract organic_results"]
    F --> G["Create SearchResult objects"]
    G --> H["Return List<SearchResult>"]
```

Configuration requirements:
- Requires the `SERPAPI_KEY` environment variable to be set
- Automatically extracts title, link, and snippet from results

Sources: [model/retriever/searching/serpapi.py:8-23](), [model/retriever/searching/serpapi.py:31-47]()

### Bing Search

Bing search is implemented using browser automation with Playwright:

```mermaid
flowchart TD
    A["Query"] --> B["BingSearcher.search()"]
    B --> C["_parse(query_bing(query))"]
    C --> D["query_bing(query)"]
    D --> E["Launch headless Chrome browser"]
    E --> F["Navigate to bing.com/search"]
    F --> G["Extract search results with CSS selectors"]
    G --> H["Create result dictionaries with title and URL"]
    H --> I["_parse() converts to SearchResult objects"]
    I --> J["Return List<SearchResult>"]
```

Key implementation details:
- Uses Playwright to automate a Chrome browser
- Extracts search results from the Bing search page
- No API key required, but slower than API-based solutions
- Does not extract snippets (sets `snip` to `None`)

Sources: [model/retriever/searching/bing_search.py:7-47](), [model/retriever/searching/bing_search.py:58-71]()

## Usage Flow

The typical usage flow for the search component:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Factory as "create_searcher()"
    participant Searcher as "SearcherInterface"
    participant Engine as "Search Engine"
    
    Client->>Factory: create_searcher("serpapi")
    Factory-->>Client: searcher (SerpAPISearcher)
    Client->>Searcher: search("what is the capital of France?")
    Searcher->>Engine: Request search results
    Engine-->>Searcher: Return raw search data
    Searcher->>Searcher: Parse into SearchResult objects
    Searcher-->>Client: List<SearchResult>
```

Sources: [model/retriever/searching/__init__.py:5-11](), [model/retriever/searching/serpapi.py:46-47](), [model/retriever/searching/bing_search.py:70-71]()

## Integration with the Retrieval Pipeline

The search component is the first step in WebGLM's retrieval pipeline:

```mermaid
graph LR
    A["User Question"] --> B["Searcher.search()"]
    B --> C["List<SearchResult>"]
    C --> D["Fetcher<br>(URLs from SearchResults)"]
    D --> E["Extractor<br>(HTML → Text)"]
    E --> F["ReferenceFilter<br>(Relevance Scoring)"]
    F --> G["Filtered References"]
```

Sources: [model/retriever/searching/searcher.py:21-22]()

## Comparison of Search Engines

| Feature | SerpAPI | Bing |
|---------|---------|------|
| Implementation | REST API | Browser automation |
| Speed | Faster | Slower |
| API Key | Required | Not required |
| Result Completeness | Title, URL, snippet | Title, URL only |
| Reliability | More reliable | Depends on page structure |
| Results per Query | Multiple (configurable) | Multiple (page dependent) |

## Example Code

Creating and using a searcher:

```python
# Import the factory function
from model.retriever.searching import create_searcher

# Create a SerpAPI searcher (requires SERPAPI_KEY environment variable)
searcher = create_searcher("serpapi")

# Or create a Bing searcher
# searcher = create_searcher("bing")

# Perform a search
results = searcher.search("what is the capital of France?")

# Process the results
for result in results:
    print(f"Title: {result.title}")
    print(f"URL: {result.url}")
    print(f"Snippet: {result.snip}")
    print("---")
```

## Limitations and Considerations

- **API Keys**: SerpAPI requires an API key, which must be set as an environment variable.
- **Rate Limits**: Both search engines may have rate limits that need to be respected.
- **Browser Automation**: The Bing searcher uses browser automation, which:
  - Is slower than API-based solutions
  - May break if Bing changes its page structure
  - Requires additional dependencies (Playwright)
- **Result Consistency**: Different search engines may return different results for the same query.
- **Error Handling**: SerpAPI implementation exits the program if the API key is not set.

By providing a unified interface for different search engines, WebGLM can flexibly source information from the web while abstracting the details of each search provider from the rest of the system.

---

# Page: Fetching

# Fetching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/retriever/fetching/__init__.py](model/retriever/fetching/__init__.py)

</details>



This document describes the Fetching component of WebGLM's ReferenceRetriever system. The Fetcher is responsible for retrieving web page content from URLs that were identified by the Searcher component.

## Purpose and Scope

The Fetcher serves as the bridge between the search results (URLs) and the content extraction process in the WebGLM pipeline. It performs three main functions:

1. Normalizing URLs (adding proper HTTP prefixes, removing duplicates)
2. Asynchronously retrieving web page content using Playwright
3. Processing responses and constructing a content dictionary for downstream components

For information about how search results are obtained, see [Searching](#2.1.1). For details on how the fetched content is processed, see [Extracting](#2.1.3).

Sources: [model/retriever/fetching/__init__.py]()

## Architecture

The Fetcher implements a straightforward architecture using asynchronous I/O to efficiently fetch multiple web pages concurrently.

### Fetcher Component Diagram

```mermaid
classDiagram
    class Fetcher {
        -loop: AsyncioEventLoop
        +__init__()
        +_pre_handle_urls(urls: List[str]): List[str]
        +fetch(urls: List[str]): Dict[str, List[str]]
    }
    
    class playwright_based_crawl_new {
        +get_raw_pages(urls: List[str], close_browser: bool)
        +results: Dict[str, Tuple]
    }
    
    Fetcher --> playwright_based_crawl_new: "uses"
```

The design follows a delegation model where:
- `Fetcher` manages the overall fetching process and URL normalization
- `playwright_based_crawl_new` handles the actual web page retrieval using Playwright (a browser automation library)

Sources: [model/retriever/fetching/__init__.py:1-38]()

## Implementation Details

### Fetcher Class

The `Fetcher` class is defined in [model/retriever/fetching/__init__.py:8-38]() and consists of three key methods:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `__init__` | Initializes an asyncio event loop | [model/retriever/fetching/__init__.py:8-11]() |
| `_pre_handle_urls` | Normalizes URLs | [model/retriever/fetching/__init__.py:14-22]() |
| `fetch` | Retrieves content from URLs | [model/retriever/fetching/__init__.py:24-38]() |

Sources: [model/retriever/fetching/__init__.py:8-38]()

### URL Normalization

The URL normalization process in the `_pre_handle_urls` method performs two key operations:

1. Deduplication: Ensures each URL appears only once in the processing list
2. Protocol addition: Adds "http://" prefix to URLs that don't specify a protocol

The method iterates through the input URLs, checks for duplicates (considering both HTTP and HTTPS variants), and ensures each URL starts with "http".

Sources: [model/retriever/fetching/__init__.py:14-22]()

### Fetching Process

The complete fetching workflow can be visualized as:

### Fetching Workflow

```mermaid
flowchart TD
    A["Input: List[str] URLs"] --> B["URL Normalization"]
    B --> C["Asynchronous Fetch"]
    C --> D["Response Processing"]
    D --> E["Output: Dict[str, List[str]]"]
    
    subgraph "URL Normalization"
        B1["_pre_handle_urls()"]
        B2["Add http:// prefix if missing"]
        B3["Remove duplicates"]
        B1 --> B2
        B2 --> B3
    end
    
    subgraph "Asynchronous Fetch"
        C1["asyncio event loop"]
        C2["get_raw_pages()"]
        C3["Playwright browser automation"]
        C1 --> C2
        C2 --> C3
    end
    
    subgraph "Response Processing"
        D1["Extract content from responses"]
        D2["Filter failed fetches"]
        D3["Build result dictionary"]
        D1 --> D2
        D2 --> D3
    end
    
    B --> B1
    C --> C1
    D --> D1
```

The `fetch` method first normalizes URLs, then uses the asyncio event loop to run the `get_raw_pages` function, which fetches web content using Playwright. After fetching, it processes the responses and returns a dictionary mapping URLs to their content.

Key points:
1. The method runs `get_raw_pages` with `close_browser=True` to ensure browser resources are released
2. Responses are retrieved from `playwright_based_crawl_new.results`
3. Only successful fetches (where `resp[1]` is truthy) are included in the result dictionary

Sources: [model/retriever/fetching/__init__.py:24-38]()

## Integration with Playwright

The actual web crawling is delegated to the `playwright_based_crawl_new` module:

```python
from .playwright_based_crawl_new import get_raw_pages
from .import playwright_based_crawl_new
```

The integration involves:
1. Calling `get_raw_pages` asynchronously with the normalized URLs
2. Setting `close_browser=True` to ensure proper resource cleanup
3. Accessing results through the `playwright_based_crawl_new.results` dictionary

The use of Playwright enables the Fetcher to handle JavaScript-rendered content, which is critical for accurately retrieving content from modern web pages.

Sources: [model/retriever/fetching/__init__.py:1-2](), [model/retriever/fetching/__init__.py:28-29]()

## Position in the WebGLM Pipeline

### WebGLM Retrieval Pipeline

```mermaid
graph TD
    Question["User Question"] --> Searcher
    
    subgraph "ReferenceRetriever"
        Searcher["Searcher<br>(SerpAPI/Bing)"] --> |"URLs"| Fetcher["Fetcher"]
        Fetcher --> |"HTML Content"| Extractor["Extractor"]
        Extractor --> |"Text Paragraphs"| Filter["ReferenceFilter"]
    end
    
    Filter --> |"Relevant References"| Generator["Generator"]
```

The Fetcher occupies a critical position in the WebGLM retrieval pipeline:
1. It receives URLs from the Searcher component
2. It retrieves the raw HTML content from those URLs
3. It passes the content to the Extractor component for text extraction
4. The extracted text is then filtered for relevance before being sent to the Generator

Sources: System architecture diagrams

## Error Handling

The Fetcher implements a pragmatic error handling approach:

1. URLs that fail to fetch (where `resp[1]` is falsy) are silently excluded from the results
2. Processing continues for other URLs even if some fail
3. A partial result dictionary is returned containing only successful fetches

This approach ensures resilience by allowing the system to continue with whatever content was successfully retrieved, rather than failing completely if some URLs are inaccessible.

Sources: [model/retriever/fetching/__init__.py:31-36]()

## Usage Example

A typical usage pattern for the Fetcher:

```python
from model.retriever.fetching import Fetcher

# Create a Fetcher instance
fetcher = Fetcher()

# Fetch content from URLs
urls = ["example.com", "wikipedia.org"]
content_dict = fetcher.fetch(urls)

# Process the fetched content
for url, content in content_dict.items():
    # Process content...
    pass
```

Note that the returned dictionary only contains entries for successfully fetched URLs, which makes it important for downstream components to work with potentially incomplete results.

Sources: [model/retriever/fetching/__init__.py:8-38]()

---

# Page: Extracting

# Extracting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/retriever/extracting/__init__.py](model/retriever/extracting/__init__.py)
- [model/retriever/extracting/extracting_by_bs4.py](model/retriever/extracting/extracting_by_bs4.py)

</details>



## Purpose and Scope

This document describes the Extracting component of WebGLM's Retriever system. The Extractor processes HTML content obtained from web pages (see [Fetching](#2.1.2)) and extracts relevant text paragraphs that can be used for answering user queries. It serves as the bridge between raw HTML content and structured text that can be filtered and processed further by the [Filtering](#2.1.4) component.

## Overview of the Extraction Process

The Extraction process converts raw HTML documents into clean text paragraphs by removing HTML markup, formatting, and irrelevant content. WebGLM implements this functionality through the `Extractor` class which provides multiple extraction methods.

```mermaid
graph TD
    HTML["HTML Content"] --> Extractor["Extractor"]
    Extractor --> |"extract_by_bs4()"| BS4["BeautifulSoup Extraction"]
    Extractor --> |"extract_by_html2text()"| H2T["html2text Extraction"]
    BS4 --> PreFilter["_pre_filter()"]
    H2T --> PreFilter
    PreFilter --> CleanParagraphs["Clean Text Paragraphs"]
```

Sources: [model/retriever/extracting/__init__.py:7-30]()

## Extractor Class

The `Extractor` class serves as the main interface for text extraction operations in WebGLM. It provides two extraction methods using different underlying libraries, with a common filtering mechanism.

```mermaid
classDiagram
    class Extractor {
        +__init__()
        -_pre_filter(paragraphs) List~str~
        +extract_by_bs4(html) List~str~
        +extract_by_html2text(html) List~str~
    }
    
    class bs4_function {
        <<function>>
        +extracting(html) List~str~
    }
    
    class html2text_function {
        <<function>>
        +html2text(html) str
    }
    
    Extractor --> bs4_function : uses
    Extractor --> html2text_function : uses
```

Sources: [model/retriever/extracting/__init__.py:7-30]()

### Extraction Methods

The `Extractor` class provides two primary extraction methods:

1. **BeautifulSoup-based extraction** (`extract_by_bs4`): Uses the BeautifulSoup library for HTML parsing and text extraction.
2. **html2text-based extraction** (`extract_by_html2text`): Uses the html2text library which converts HTML to markdown and then extracts text.

Both methods ultimately apply the same `_pre_filter` function to clean and standardize the extracted text paragraphs.

Sources: [model/retriever/extracting/__init__.py:26-30]()

## BeautifulSoup Extraction

The BeautifulSoup-based extraction is implemented in the `extracting` function in the `extracting_by_bs4.py` file. This function:

1. Replaces newlines with spaces in the HTML to normalize whitespace
2. Uses BeautifulSoup to parse the HTML
3. Attempts to extract text from the `<body>` element if available
4. Falls back to extracting text from the entire document if `<body>` is not found
5. Splits the text by newlines and filters out empty lines

```mermaid
flowchart TD
    Input["HTML Input"] --> ReplaceNewlines["Replace \n with spaces"]
    ReplaceNewlines --> ParseHTML["Parse with BeautifulSoup"]
    ParseHTML --> BodyCheck{"Find <body>?"}
    BodyCheck -->|"Yes"| BodyText["Extract text from body"]
    BodyCheck -->|"No"| FullText["Extract text from full document"]
    BodyText --> SplitText["Split by newlines"]
    FullText --> SplitText
    SplitText --> FilterEmpty["Filter empty lines"]
    FilterEmpty --> Output["Return paragraphs list"]
```

Sources: [model/retriever/extracting/extracting_by_bs4.py:9-23]()

## Text Pre-filtering

After extraction, all text paragraphs go through a pre-filtering process implemented in the `_pre_filter` method. This process ensures that the extracted text is clean and of appropriate length for further processing:

| Filter Step | Description |
|-------------|-------------|
| Strip whitespace | Removes leading and trailing whitespace |
| Remove citations | Removes citation markers in the format `[n]` using regex |
| Length filtering | Discards paragraphs shorter than 50 characters |
| Length truncation | Truncates paragraphs longer than 1200 characters and adds "..." |

```mermaid
flowchart TD
    Input["Raw Paragraphs"] --> ForEach["For each paragraph"]
    
    subgraph ForEach
        Strip["Strip whitespace"] --> RemoveCitations["Remove [n] citations"]
        RemoveCitations --> LengthCheck{"Length < 50?"}
        LengthCheck -->|"Yes"| Skip["Skip paragraph"]
        LengthCheck -->|"No"| LongCheck{"Length > 1200?"}
        LongCheck -->|"Yes"| Truncate["Truncate to 1200 chars + '...'"]
        LongCheck -->|"No"| Keep["Keep paragraph as is"]
        Truncate --> AddToList["Add to result list"]
        Keep --> AddToList
    end
    
    ForEach --> Output["Filtered Paragraphs"]
```

Sources: [model/retriever/extracting/__init__.py:11-24]()

## Integration in the Retrieval Pipeline

The Extractor is a key component in the WebGLM retrieval pipeline, processing HTML content into clean text paragraphs that can be used for relevance filtering and answer generation.

```mermaid
graph LR
    Question["User Question"] --> Searcher["Searcher"]
    Searcher --> |"Search Results (URLs)"| Fetcher["Fetcher"]
    Fetcher --> |"HTML Content"| Extractor["Extractor"]
    Extractor --> |"Text Paragraphs"| Filter["Reference Filter"]
    Filter --> |"Relevant References"| Generator["Generator"]
```

The extraction phase transforms raw HTML content into processed text that is more suitable for:
1. Filtering based on relevance to the question
2. Computing embeddings for vector-based similarity scoring
3. Including in prompts for the language model

Sources: [model/retriever/extracting/__init__.py:7-30](), [model/retriever/extracting/extracting_by_bs4.py:9-23]()

## Summary

The Extracting component in WebGLM serves the critical role of transforming raw HTML content into clean, well-structured text paragraphs. It provides multiple extraction methods with a unified filtering process to ensure consistency in the output format. This component bridges the gap between web content retrieval and semantic processing, preparing text for the subsequent filtering and generation stages.

---

# Page: Filtering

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

# Page: Generator

# Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model/modeling_webglm.py](model/modeling_webglm.py)

</details>



The Generator component is the central processing unit of the WebGLM system responsible for producing human-like responses to user questions based on web content retrieved by the Retriever component. This document details the architecture, implementation, and operation of the Generator within the WebGLM system.

For information about how the system retrieves web content, see [Retriever](#2.1).

## 1. Overview

The Generator in WebGLM is described as a "Bootstrapped Generator" that leverages pre-trained language models to generate coherent, informative responses based on the retrieved web references.

```mermaid
graph TD
    subgraph "WebGLM System"
        direction LR
        Retriever["ReferenceRetriever"] --> |"References<br>(Web Content)"| Generator
        Generator["Generator<br>(GLM-based Model)"] --> |"Generated Response"| Scorer
    end
    
    User([User]) --> |"Question"| Retriever
    Scorer --> |"Final Answer"| User
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Retriever,Generator,Scorer component;
```

Sources: [README.md:50-58](), [model/modeling_webglm.py:1-10]()

## 2. Implementation Details

The Generator is implemented as a sequence-to-sequence language model based on the General Language Model (GLM) architecture. It accepts a specially formatted prompt containing the retrieved references and the user's question, then generates a comprehensive answer.

### 2.1 Model Architecture

The WebGLM system uses two versions of the Generator:
- WebGLM-2B: A 2-billion parameter model
- WebGLM-10B: A 10-billion parameter model (default)

Both are implemented as seq2seq language models loaded via the Hugging Face Transformers library.

```mermaid
classDiagram
    class WebGLM {
        -ref_retriever: ReferenceRetriever
        -tokenizer: AutoTokenizer
        -model: AutoModelForSeq2SeqLM
        +query(question): Dict
        +stream_query(question): Generator
    }
    
    class AutoModelForSeq2SeqLM {
        +from_pretrained()
        +generate()
    }
    
    class AutoTokenizer {
        +from_pretrained()
        +build_inputs_for_generation()
    }
    
    WebGLM --> AutoModelForSeq2SeqLM: uses
    WebGLM --> AutoTokenizer: uses
```

Sources: [model/modeling_webglm.py:5-14](), [README.md:3]()

### 2.2 Generation Process

The Generator follows a specific sequence of operations to produce answers:

1. Receives retrieved references from the Retriever
2. Constructs a prompt by concatenating references and the question
3. Tokenizes the input and prepares it for the model
4. Generates a response using the seq2seq model
5. Post-processes the output to extract the clean answer

```mermaid
sequenceDiagram
    participant User
    participant WebGLM
    participant Retriever as "ReferenceRetriever"
    participant Generator as "GLM Model"
    
    User->>WebGLM: query(question)
    WebGLM->>Retriever: query(question)
    Retriever-->>WebGLM: references
    
    Note over WebGLM: Construct prompt with references
    
    WebGLM->>Generator: generate(prompt)
    Generator-->>WebGLM: model_output
    
    Note over WebGLM: Extract answer using regex
    
    WebGLM-->>User: {answer, references}
```

Sources: [model/modeling_webglm.py:16-32]()

## 3. Prompt Structure

The Generator uses a carefully structured prompt format to process information effectively:

```
Reference [1]: {reference_text_1}\
Reference [2]: {reference_text_2}\
...
Reference [n]: {reference_text_n}\
Question: {user_question}\
Answer: [gMASK]
```

This format presents the references in a numbered list followed by the user's question and a special token `[gMASK]` that signals the model to generate text at that position.

Sources: [model/modeling_webglm.py:20-24]()

## 4. Model Initialization and Loading

The Generator is initialized as part of the main WebGLM class. It loads both the tokenizer and model from the specified checkpoint path.

```python
# WebGLM initialization process
self.tokenizer = AutoTokenizer.from_pretrained(webglm_ckpt_path, trust_remote_code=True)
self.model = AutoModelForSeq2SeqLM.from_pretrained(webglm_ckpt_path, trust_remote_code=True)
self.model = self.model.half()  # Convert to half precision for memory efficiency
if device:
    self.model.to(device)  # Move model to specified device (GPU/CPU)
self.model.eval()  # Set model to evaluation mode
```

Sources: [model/modeling_webglm.py:9-14]()

## 5. Query Processing

The WebGLM class provides two methods for querying the Generator:

1. `query`: Synchronous method that returns complete response
2. `stream_query`: Generator method that yields partial responses (references first, then answer)

### 5.1 Regular Query

The `query` method processes questions in a single pass:

```mermaid
flowchart TD
    A["query(question)"] --> B["Get references from retriever"]
    B --> C{"References found?"}
    C -->|"No"| D["Return empty answer"]
    C -->|"Yes"| E["Construct prompt with references"]
    E --> F["Tokenize input"]
    F --> G["Generate response with model"]
    G --> H["Extract answer with regex"]
    H --> I["Return answer and references"]
```

Sources: [model/modeling_webglm.py:16-32]()

### 5.2 Streaming Query

The `stream_query` method provides a progressive response experience:

1. First yields the retrieved references
2. Then performs generation
3. Finally yields the complete answer

This allows for a more interactive user experience where initial references can be displayed while the model is generating the complete answer.

Sources: [model/modeling_webglm.py:34-52]()

## 6. Training the Generator

The Generator can be trained using the WebGLM-QA dataset. The training process follows standard seq2seq training procedures as implemented in the GLM framework.

### 6.1 Training Data

The training data (WebGLM-QA) can be downloaded using the provided script:

```bash
python download.py generator-training-data
```

The data is preprocessed into a seq2seq format suitable for immediate use in training.

Sources: [README.md:156-165]()

### 6.2 Training Process

Training the Generator follows the seq2seq training approach from the GLM repository. The README indicates that further details can be found in the GLM repository.

Sources: [README.md:167-168]()

## 7. Integration with Other Components

The Generator is tightly integrated with the other components of WebGLM:

1. It consumes references from the Retriever
2. Its output may be evaluated by the Scorer (though this isn't directly shown in the provided code)
3. The final answer is returned to the user through the interface

In the overall system, the Generator is the component that transforms raw web content into coherent, informative answers.

Sources: [model/modeling_webglm.py:5-32](), [README.md:50-58]()

## 8. Usage Examples

The Generator component is instantiated and used as part of the WebGLM class. Here's how it's typically used:

```python
# Initialize WebGLM (which includes the Generator)
webglm = WebGLM(webglm_ckpt_path, retriever_ckpt_path, device)

# Query for an answer
result = webglm.query("What is the capital of France?")
answer = result["answer"]  # The generated answer
references = result["references"]  # The web references used

# Or use streaming for progressive display
for partial_result in webglm.stream_query("What is the capital of France?"):
    if "references" in partial_result:
        # Display references
    if "answer" in partial_result:
        # Display answer
```

Sources: [model/modeling_webglm.py:16-52]()

---

# Page: Scorer

# Scorer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Human Preference-aware Scorer is a critical component of the WebGLM system responsible for evaluating the quality of generated responses based on human preferences. It functions as the final quality control layer in the WebGLM pipeline, ensuring that responses provided to users are not only factually relevant but also align with human expectations for clarity, coherence, and usefulness.

For information about the overall WebGLM architecture, see [Architecture](#1.1).

## 1. Purpose and Functionality

The Scorer serves several key functions in the WebGLM system:

1. **Quality Estimation**: Evaluates the quality of responses generated by the Bootstrapped Generator
2. **Human Preference Alignment**: Applies criteria that align with human judgments of response quality
3. **Response Filtering**: Helps filter out low-quality or inappropriate responses
4. **Quality Control**: Acts as a quality assurance mechanism before responses are presented to users

Sources: [README.md:57-58]()

## 2. Position in the WebGLM Pipeline

The Scorer operates at the end of the WebGLM question-answering pipeline, after the Generator has produced a response based on retrieved web content.

```mermaid
flowchart LR
    subgraph "WebGLM Pipeline"
        User["User Question"] --> Retriever["LLM-augmented Retriever"]
        Retriever --> |"Web References"| Generator["Bootstrapped Generator"]
        Generator --> |"Generated Response"| Scorer["Human Preference-aware Scorer"]
        Scorer --> |"Quality-Assessed Response"| Output["Final Answer"]
    end
```

Sources: [README.md:50-52](), [README.md:56-58]()

## 3. Quality Assessment Criteria

The Scorer evaluates responses based on several dimensions that reflect human preferences:

| Criterion | Description |
|-----------|-------------|
| Factual Correctness | Assesses whether the response contains accurate information |
| Relevance | Evaluates how well the response addresses the original question |
| Comprehensiveness | Measures the completeness of the answer |
| Clarity | Checks if the response is well-structured and easy to understand |
| Conciseness | Evaluates whether the response is appropriately concise |

The specific weighting of these criteria is calibrated based on models of human preference derived from the WebGLM training process.

Sources: [README.md:58]()

## 4. Technical Architecture

The Scorer functions as a quality estimation module that takes generated responses as input and produces quality scores as output.

```mermaid
classDiagram
    class ScorerInterface {
        <<interface>>
        +score(response, question, references) float
    }
    
    class HumanPreferenceScorer {
        -preference_model
        +score(response, question, references) float
        -preprocess_inputs()
        -calculate_score()
    }
    
    ScorerInterface <|.. HumanPreferenceScorer
```

The scoring process follows a multi-step evaluation:

```mermaid
flowchart TD
    Input["Inputs:\n- Generated Response\n- Original Question\n- Web References"] --> Preprocess["Preprocess Inputs"]
    Preprocess --> FeatureExtraction["Extract Quality Features"]
    FeatureExtraction --> ScoreCalculation["Calculate Quality Score"]
    ScoreCalculation --> PostProcess["Post-process Score"]
    PostProcess --> Output["Quality Score"]
```

Sources: [README.md:58]()

## 5. Integration with Generation Pipeline

The Scorer is integrated into the overall generation pipeline, working alongside the Retriever and Generator components to produce high-quality answers.

```mermaid
sequenceDiagram
    participant User
    participant Retriever as "LLM-augmented Retriever"
    participant Generator as "Bootstrapped Generator"
    participant Scorer as "Human Preference-aware Scorer"
    
    User->>Retriever: Question
    Retriever->>Retriever: Search and retrieve web content
    Retriever->>Generator: Web references + Question
    Generator->>Generator: Generate candidate response
    Generator->>Scorer: Candidate response
    Scorer->>Scorer: Evaluate response quality
    Scorer->>User: Quality-verified response
```

Sources: [README.md:56-58]()

## 6. Human Preference Modeling

The Scorer is designed to prioritize human preferences in its evaluation process. This is achieved through training on datasets that capture human judgments about response quality.

The preference modeling process involves:

1. **Data Collection**: Gathering human judgments about response quality
2. **Feature Extraction**: Identifying features that correlate with human preferences
3. **Model Training**: Training a model to predict human quality judgments
4. **Calibration**: Fine-tuning the model to align with diverse human preferences

Sources: [README.md:58]()

## 7. Practical Applications

The Human Preference-aware Scorer significantly enhances WebGLM's usefulness in real-world applications by:

- Ensuring responses are factual and informative
- Maintaining consistency in response quality
- Aligning with user expectations for helpful answers
- Filtering out potentially misleading or low-quality content

The real application cases in the WebGLM documentation demonstrate how the Scorer helps ensure high-quality responses across diverse topics and question types.

Sources: [README.md:198-254]()

## 8. Relationship to Training Process

The Scorer's preference models benefit from the WebGLM training pipeline, particularly the human preference alignment training that forms part of the overall system development.

```mermaid
flowchart LR
    TrainingData["WebGLM-QA Dataset"] --> PreferenceModeling["Human Preference Modeling"]
    PreferenceModeling --> ScorerModel["Scorer Preference Model"]
    ScorerModel --> WebGLMSystem["WebGLM System"]
```

Sources: [README.md:152-168]()

The Scorer represents a critical advancement in making LLM-based question answering systems more aligned with human preferences, ultimately resulting in more useful and trustworthy responses.

---

# Page: Usage

# Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [arguments.py](arguments.py)

</details>



This page provides comprehensive instructions for using the WebGLM system. It covers both the command-line interface and web service options, along with the configuration parameters and environment setup required to run WebGLM effectively. For installation instructions, see [Installation and Setup](#1.2).

## WebGLM Usage Overview

WebGLM is a web-enhanced question answering system that integrates web search capabilities with a pre-trained language model. The system can be used through two primary interfaces:

1. Command Line Interface (CLI) - For terminal-based interaction
2. Web Service - For browser-based interaction through a user interface

### System Architecture from Usage Perspective

The following diagram illustrates the main components that users interact with when using WebGLM:

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["cli_demo.py<br>(Command Line Interface)"]
        Web["web_demo.py<br>(Web Service)"]
    end
    
    subgraph "Core WebGLM System"
        WebGLM["WebGLM Class<br>(High-level QA System)"]
        ReferenceRetriever["ReferenceRetriever Class<br>(Web Content Retrieval)"]
        Generator["Generator Class<br>(Text Generation)"]
    end
    
    subgraph "Search Components"
        SearcherInterface["SearcherInterface<br>(Abstract Search API)"]
        SerpAPISearcher["SerpAPISearcher Class<br>(SerpAPI Implementation)"]
        BingSearcher["BingSearcher Class<br>(Bing Implementation)"]
    end
    
    CLI --> WebGLM
    Web --> WebGLM
    
    WebGLM --> ReferenceRetriever
    WebGLM --> Generator
    
    ReferenceRetriever --> SearcherInterface
    SearcherInterface <-- "implements" --> SerpAPISearcher
    SearcherInterface <-- "implements" --> BingSearcher
```

Sources: [README.md:48-66]()

## Environment Setup Required for Usage

Before using WebGLM, you need to set up certain environment variables and API keys:

1. **SerpAPI Key** - Required if using SerpAPI for web searches
2. **Retriever Checkpoint** - Need to be downloaded and its path set as an environment variable

### Prepare SerpAPI Key

For web searching capabilities, WebGLM uses either SerpAPI or Bing. If using SerpAPI:

```bash
export SERPAPI_KEY="YOUR_KEY"
```

If you prefer not to use SerpAPI, you can use Bing search by adding the `--searcher bing` flag when running WebGLM.

Sources: [README.md:89-99]()

### Prepare Retriever Checkpoint

After downloading the retriever checkpoint (see [Installation and Setup](#1.2)), set the environment variable:

```bash
export WEBGLM_RETRIEVER_CKPT=./download/retriever-pretrained-checkpoint
```

Sources: [README.md:100-102]()

## Command Line Interface

WebGLM's CLI provides a terminal-based interface for interacting with the system. The basic command syntax is:

```bash
python cli_demo.py [options]
```

### CLI Options

The following table shows the main command-line options available:

| Option | Description | Default |
|--------|-------------|---------|
| `-w, --webglm_ckpt_path` | Path to WebGLM checkpoint | `THUDM/WebGLM` |
| `-r, --retriever_ckpt_path` | Path to retriever checkpoint | `$WEBGLM_RETRIEVER_CKPT` |
| `-d, --device` | Device to run the model | `cuda` |
| `-b, --filter_max_batch_size` | Max batch size for retriever | `50` |
| `-s, --serpapi_key` | SerpAPI key | `$SERPAPI_KEY` |
| `--searcher` | Search engine to use (serpapi or bing) | `serpapi` |

Sources: [arguments.py:3-16](), [README.md:124-141]()

### Command Line Examples

The following examples demonstrate common usage patterns for the CLI:

**Using WebGLM-10B model (default):**
```bash
python cli_demo.py
```

**Using WebGLM-2B model:**
```bash
python cli_demo.py -w THUDM/WebGLM-2B
```

**Using Bing search instead of SerpAPI:**
```bash
python cli_demo.py --searcher bing
```

**Combining options:**
```bash
python cli_demo.py -w THUDM/WebGLM-2B --searcher bing -d cuda:0
```

Sources: [README.md:124-141]()

### CLI Interaction Flow

The following diagram illustrates the interaction flow when using the CLI:

```mermaid
sequenceDiagram
    actor User
    participant CLI as "cli_demo.py"
    participant System as "WebGLM System"
    participant Searcher as "SearcherInterface"
    participant LLM as "Generator Model"
    
    User->>CLI: "python cli_demo.py [options]"
    CLI->>System: "Initialize WebGLM"
    System->>Searcher: "Configure search engine"
    System->>LLM: "Load language model"
    Note over System: "System ready for queries"
    
    User->>CLI: "Enter question"
    CLI->>System: "Process question"
    System->>Searcher: "search(query)"
    Searcher-->>System: "Return search results"
    System->>LLM: "Generate response with context"
    LLM-->>System: "Return generated text"
    System-->>CLI: "Format response"
    CLI-->>User: "Display answer"
```

Sources: [README.md:124-141]()

## Web Service

WebGLM can also be run as a web service, providing a browser-based interface. The command syntax is similar to the CLI:

```bash
python web_demo.py [options]
```

### Web Service Options

The web service accepts the same command-line options as the CLI. The most common usage is:

```bash
python web_demo.py -w THUDM/WebGLM-2B --searcher bing
```

This starts a web server that you can access through your browser.

Sources: [README.md:143-150]()

### Web Service Architecture

The following diagram illustrates the connection between command-line arguments and system components when starting the web service:

```mermaid
graph TD
    subgraph "Command Line Arguments" 
        WebGLMCkpt["-w, --webglm_ckpt_path"]
        RetrieverCkpt["-r, --retriever_ckpt_path"]
        Device["-d, --device"]
        BatchSize["-b, --filter_max_batch_size"]
        SerpAPIKey["-s, --serpapi_key"]
        Searcher["--searcher"]
    end
    
    subgraph "System Components"
        WebDemo["web_demo.py"]
        WebGLM["WebGLM Class"]
        ReferenceRetriever["ReferenceRetriever Class"]
        FilterComponent["ReferenceFilter Class"]
        SearchComponent["SerpAPISearcher/BingSearcher"]
    end
    
    WebGLMCkpt --> WebGLM
    RetrieverCkpt --> ReferenceRetriever
    Device --> WebGLM
    BatchSize --> FilterComponent
    SerpAPIKey --> SearchComponent
    Searcher --> SearchComponent
    
    WebDemo --> WebGLM
```

Sources: [arguments.py:3-16](), [README.md:143-150]()

## Common Usage Patterns

WebGLM can answer a wide variety of questions, including:

1. **Factual questions** - Questions about facts, events, or general knowledge
2. **Opinion-based questions** - Questions seeking perspectives on topics
3. **Technical questions** - Questions about technology, science, or specialized fields
4. **Advice-seeking questions** - Questions asking for suggestions or recommendations

### Example Usage Flow

```mermaid
graph TD
    Start["Start WebGLM<br>(CLI or Web)"] --> Query["Enter Query/Question"]
    Query --> Search["System searches web<br>for relevant information"]
    Search --> Generate["System generates answer<br>using retrieved context"]
    Generate --> Display["System displays answer<br>with cited sources"]
    Display --> NextQuery["Ask another question<br>or exit"]
    NextQuery --> |"New question"| Query
    NextQuery --> |"Exit"| End["End session"]
```

Sources: [README.md:198-254]()

## Troubleshooting

Here are some common issues and their solutions:

| Issue | Solution |
|-------|----------|
| Missing SerpAPI key | Set the `SERPAPI_KEY` environment variable or use `--searcher bing` |
| Missing retriever checkpoint | Download the checkpoint and set `WEBGLM_RETRIEVER_CKPT` |
| Insufficient memory | Use WebGLM-2B model instead of WebGLM-10B |
| Slow performance | Use a smaller batch size with `-b` option |

Sources: [README.md:89-102](), [arguments.py:3-16]()

## Advanced Command Line Arguments

For more advanced use cases, WebGLM supports additional arguments for evaluation and benchmarking:

| Option | Description |
|--------|-------------|
| `-t, --task` | Evaluate task (nq_open, web_questions, triviaqa) |
| `-p, --evaluate_task_data_path` | Data path for evaluation task |

Sources: [arguments.py:18-24]()

For information about training WebGLM components, see [Training](#4).

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [arguments.py](arguments.py)

</details>



This document provides comprehensive details on how to use WebGLM through its command line interface. The CLI allows users to interact directly with WebGLM's question-answering capabilities from a terminal environment. For information on using WebGLM as a web service instead, see [Web Service](#3.2).

## Overview

The WebGLM CLI enables users to input questions and receive answers enhanced with web search results. The command line interface is implemented in the `cli_demo.py` script, which serves as the entry point for command line interaction with the system.

```mermaid
graph TD
    User["User"] -- "Question" --> CLI["CLI Interface<br>cli_demo.py"]
    CLI --> WebGLM["WebGLM System"]
    WebGLM -- "Search and<br>Generate" --> Answer["Generated Answer"]
    Answer --> CLI
    CLI -- "Display Results" --> User
```

Sources: [README.md:123-141]()

## Getting Started

### Prerequisites

Before running the CLI, ensure you have:

1. Installed all required dependencies
2. Set up a search API (either SerpAPI key or Bing search)
3. Downloaded the retriever checkpoint

```mermaid
flowchart TD
    subgraph "Setup Process"
        A["Install Dependencies<br>pip install -r requirements.txt"] --> B["Set Environment Variables"]
        B --> C["Download Retriever Checkpoint"]
    end
    
    subgraph "Environment Variables"
        D["SERPAPI_KEY='your_key'"] 
        E["WEBGLM_RETRIEVER_CKPT='path/to/checkpoint'"]
    end
    
    C -- "Use download.py" --> F["python download.py retriever-pretrained-checkpoint"]
    B --> D
    B --> E
```

Sources: [README.md:66-121]()

### Running the CLI

To start the WebGLM command line interface, use the `cli_demo.py` script with appropriate arguments.

Basic usage:

```
python cli_demo.py [options]
```

Sources: [README.md:125-141]()

## Command Line Arguments

The CLI supports several command line arguments to customize its behavior. These arguments are processed through the `arguments.py` module.

| Argument | Short | Default | Description |
|----------|-------|---------|-------------|
| `--webglm_ckpt_path` | `-w` | `THUDM/WebGLM` | Path to the WebGLM checkpoint |
| `--retriever_ckpt_path` | `-r` | `$WEBGLM_RETRIEVER_CKPT` | Path to the retriever checkpoint |
| `--device` | `-d` | `cuda` | Device to run the model (cuda, cpu) |
| `--filter_max_batch_size` | `-b` | `50` | Maximum batch size for the retriever |
| `--serpapi_key` | `-s` | `$SERPAPI_KEY` | SerpAPI key for web search |
| `--searcher` | | `serpapi` | Searcher to use (serpapi or bing) |

Sources: [arguments.py:1-16]()

## Usage Examples

### Running with the Default WebGLM-10B Model

```
python cli_demo.py
```

This command runs the CLI with the default WebGLM-10B model, using SerpAPI for web searches.

### Running with WebGLM-2B Model

```
python cli_demo.py -w THUDM/WebGLM-2B
```

This runs the CLI with the smaller WebGLM-2B model, which requires less computational resources.

### Using Bing Search Instead of SerpAPI

```
python cli_demo.py --searcher bing
```

This switches the search engine from SerpAPI to Bing, which uses a local browser environment (playwright).

### Combining Options

```
python cli_demo.py -w THUDM/WebGLM-2B --searcher bing -d cpu
```

This runs WebGLM-2B on CPU using Bing search.

Sources: [README.md:125-141]()

## CLI Workflow

The following diagram illustrates the internal workflow of the CLI when processing a user query:

```mermaid
sequenceDiagram
    participant User
    participant cli_demo.py as "cli_demo.py"
    participant WebGLMPipeline as "WebGLM Pipeline"
    participant ReferenceRetriever as "Reference Retriever"
    participant SearchAPI as "Search API (SerpAPI/Bing)"
    participant Generator as "Generator (WebGLM Model)"
    
    User->>cli_demo.py: Input Question
    cli_demo.py->>WebGLMPipeline: Forward Question
    WebGLMPipeline->>ReferenceRetriever: Query for References
    ReferenceRetriever->>SearchAPI: Search Web
    SearchAPI-->>ReferenceRetriever: Return Search Results
    ReferenceRetriever->>ReferenceRetriever: Fetch & Process Content
    ReferenceRetriever-->>WebGLMPipeline: Return References
    WebGLMPipeline->>Generator: Generate Answer with References
    Generator-->>WebGLMPipeline: Return Generated Answer
    WebGLMPipeline-->>cli_demo.py: Return Final Answer
    cli_demo.py-->>User: Display Answer
```

Sources: [README.md:48-59]()

## CLI Code Structure

The following diagram shows how the command line arguments defined in `arguments.py` are processed and passed to the WebGLM system components:

```mermaid
classDiagram
    class cli_demo {
        main()
        parse_args()
        create_pipeline()
        interact_loop()
    }
    
    class arguments {
        add_model_config_args()
        add_evaluation_args()
        get_args()
    }
    
    class WebGLMPipeline {
        __init__(args)
        create_retriever()
        create_generator()
        query(question)
    }
    
    class Searcher {
        <<interface>>
        search(query)
    }
    
    class SerpAPISearcher {
        search(query)
    }
    
    class BingSearcher {
        search(query)
    }
    
    cli_demo --> arguments: uses
    cli_demo --> WebGLMPipeline: creates
    WebGLMPipeline --> Searcher: uses
    Searcher <|-- SerpAPISearcher
    Searcher <|-- BingSearcher
```

Sources: [arguments.py:1-36]()

## Interactive Session Example

When running the CLI, users interact with WebGLM through an interactive session. After launching the CLI, the system waits for user input. Users type their questions, and WebGLM processes them, retrieving relevant web content and generating answers.

Here's what a typical interactive session looks like:

1. User launches the CLI with desired options
2. CLI initializes the WebGLM pipeline, loading models and components
3. CLI prompts for user input
4. User types a question
5. WebGLM processes the question, showing the search and generation process
6. WebGLM displays the answer
7. CLI returns to waiting for the next question
8. User can exit with Ctrl+C or specific exit command

Sources: [README.md:123-141]()

## Troubleshooting

Common issues users might encounter when using the CLI:

1. **SerpAPI Key errors**: Ensure the SERPAPI_KEY environment variable is correctly set or provided via command line
2. **Missing retriever checkpoint**: Verify the retriever checkpoint is downloaded and the path is correctly set
3. **GPU memory issues**: If encountering out-of-memory errors, try using the WebGLM-2B model instead of WebGLM-10B
4. **Bing search issues**: Make sure playwright is correctly installed with the necessary browser dependencies

Sources: [README.md:66-97]()

## Advanced Usage

The CLI can also be used for evaluation tasks by specifying evaluation-related arguments:

| Argument | Description |
|----------|-------------|
| `--task` | Evaluation task (nq_open, web_questions, triviaqa) |
| `--evaluate_task_data_path` | Path to the evaluation task data |

For example, to evaluate on TriviaQA:

```
bash scripts/triviaqa.sh
```

Sources: [arguments.py:18-24](), [README.md:188-196]()

## Conclusion

The WebGLM Command Line Interface provides a flexible and powerful way to interact with the WebGLM question-answering system directly from your terminal. It offers various configuration options to adapt to different use cases and hardware capabilities, from running the full 10B parameter model on high-end GPUs to using the more lightweight 2B model on machines with limited resources.

---

# Page: Web Service

# Web Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)

</details>



This document explains how to set up, run, and use the WebGLM web service, which provides a browser-based interface for interacting with the WebGLM question-answering system. For information about using the command-line interface instead, see [Command Line Interface](#3.1).

## Overview

The WebGLM web service provides a user-friendly, browser-based interface for submitting questions to the WebGLM system and viewing the responses, complete with cited web sources. The web service wraps the core WebGLM functionality in a web server that handles user requests and renders the responses in an easy-to-use interface.

```mermaid
graph TD
    subgraph "WebGLM System Overview"
        User(["User"]) --> |"Accesses"| WebUI["Web Interface"]
        WebUI --> |"Sends question"| Server["Web Server<br>web_demo.py"]
        Server --> |"Processes request"| WebGLM["WebGLM Core System"]
        WebGLM --> |"Returns answer"| Server
        Server --> |"Renders response"| WebUI
        WebUI --> |"Displays answer"| User
    end
```

Sources: [README.md:145-150]()

## Starting the Web Service

The WebGLM web service is implemented in the `web_demo.py` script, which can be run with the same arguments as the CLI demo script.

### Basic Usage

To start the web service using the default WebGLM-10B model:

```bash
python web_demo.py
```

To use the smaller WebGLM-2B model:

```bash
python web_demo.py -w THUDM/WebGLM-2B
```

### Configuration Options

The web service supports various configuration options, identical to those for the CLI:

| Option | Description |
|--------|-------------|
| `-w, --weight` | Model weight path or Hugging Face model name (default: THUDM/WebGLM) |
| `--searcher` | Searcher backend to use: "serpapi" (default) or "bing" |
| `--port` | Port number for the web server (default: 7860) |
| `--share` | Whether to create a public URL for sharing access |

### Required Environment Variables

Before running the web service, ensure that you've set up the required environment variables:

```bash
export WEBGLM_RETRIEVER_CKPT=./download/retriever-pretrained-checkpoint
export SERPAPI_KEY="YOUR_SERPAPI_KEY"  # Required if using serpapi searcher
```

Sources: [README.md:95-102](), [README.md:145-150]()

## Web Service Architecture

The WebGLM web service follows a typical web application architecture, with a Python-based backend server and a browser-based frontend interface.

```mermaid
classDiagram
    class WebDemoApplication {
        +__init__(model_name_or_path, searcher_name)
        +launch(port, share)
        -create_webglm_instance()
        -handle_question(question)
    }
    
    class WebGLM {
        +query(question)
        -retrieve_references(question)
        -generate_answer(question, references)
        -score_answer(answer)
    }
    
    class Searcher {
        <<interface>>
        +search(query)
    }
    
    class SerpAPISearcher {
        +search(query)
    }
    
    class BingSearcher {
        +search(query)
    }
    
    WebDemoApplication --> WebGLM : uses
    WebGLM --> Searcher : uses
    Searcher <|.. SerpAPISearcher
    Searcher <|.. BingSearcher
```

Sources: [README.md:145-150]()

### Server Implementation

The web service backend is implemented in `web_demo.py`, which:

1. Initializes the WebGLM system with the specified model weights
2. Sets up a web server (using Gradio) to handle HTTP requests
3. Implements the request handling logic for processing questions
4. Returns formatted responses to the frontend

### Frontend Implementation

The web service provides a user interface that allows:

1. Entering questions in a text input field
2. Submitting questions to the WebGLM system
3. Viewing answers with cited web sources
4. Viewing the references used to generate the answer

## User Interaction Flow

The following sequence diagram illustrates how a user interacts with the WebGLM system through the web service:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Web Interface"
    participant Server as "Web Server (web_demo.py)"
    participant WebGLM as "WebGLM Core"
    participant Searcher as "Searcher (SerpAPI/Bing)"
    participant Generator as "Generator"
    participant Scorer as "Scorer"
    
    User->>WebUI: Enter question
    User->>WebUI: Click Submit
    WebUI->>Server: Send question
    Server->>WebGLM: Process question
    WebGLM->>Searcher: Search for relevant content
    Searcher-->>WebGLM: Return search results
    WebGLM->>WebGLM: Fetch and extract content
    WebGLM->>Generator: Generate answer
    Generator-->>WebGLM: Return generated answer
    WebGLM->>Scorer: Score answer quality
    Scorer-->>WebGLM: Return quality score
    WebGLM-->>Server: Return final answer with references
    Server-->>WebUI: Return formatted response
    WebUI-->>User: Display answer with references
```

Sources: [README.md:145-150]()

## Example Screenshots

The WebGLM web service provides a clean interface for interacting with the system. The interface displays both the generated answer and the references used to create it.

Here's what the user sees when interacting with the web service:

1. A text input field for entering questions
2. The generated answer in response to the question
3. A list of references with links to the original sources

The real application cases shown in the README demonstrate examples of questions answered through the web interface.

Sources: [README.md:199-250]()

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Web service fails to start | Ensure all required environment variables are set |
| No search results | Check SERPAPI_KEY if using serpapi or check internet connection if using bing |
| Model fails to load | Ensure you have sufficient GPU memory or use the smaller WebGLM-2B model |
| Slow response times | Complex questions require more processing time, especially with web content fetching |

### Browser Compatibility

The web service should work with all modern web browsers. If you encounter issues with a specific browser, try using Chrome or Firefox as alternatives.

## Advanced Configuration

### Using with Different Search Backends

WebGLM supports multiple search backends:

1. **SerpAPI**: The default option, requires an API key
   ```bash
   python web_demo.py  # Uses SerpAPI by default
   ```

2. **Bing**: Uses local browser environment via playwright
   ```bash
   python web_demo.py --searcher bing
   ```

Sources: [README.md:95-102](), [README.md:145-150]()

### Public Sharing

To create a public URL that allows others to access your WebGLM web service:

```bash
python web_demo.py --share
```

This creates a temporary public URL using Gradio's sharing feature, which remains active as long as the web service is running.

## Conclusion

The WebGLM web service provides a convenient way to interact with the WebGLM question-answering system through a browser interface. It requires minimal setup once the environment variables and dependencies are in place, and it supports the same functionality as the command-line interface in a more user-friendly format.

For more information about the underlying components that power the web service, see the [Retriever](#2.1), [Generator](#2.2), and [Scorer](#2.3) documentation pages.

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [train_retriever.py](train_retriever.py)

</details>



This page documents the training processes for WebGLM's core components. WebGLM requires training of two primary components: the Bootstrapped Generator and the LLM-augmented Retriever. For general usage information of the trained system, see [Usage](#3).

## Training Overview

WebGLM's training consists of two separate training pipelines:

1. **Generator Training**: Training the GLM-based language model to produce high-quality responses based on retrieved references
2. **Retriever Training**: Training the retriever component to effectively identify and rank relevant web content

```mermaid
flowchart TD
    subgraph "WebGLM Training"
        direction TB
        
        subgraph "Generator Training"
            WebGLMQA["WebGLM-QA Dataset"] --> GLMTraining["GLM seq2seq Training"]
            GLMTraining --> WebGLMModel["WebGLM-2B/10B Models"]
        end
        
        subgraph "Retriever Training"
            RetrieverData["Retriever Training Dataset"] --> ContrastiveLearning["Contrastive Learning"]
            ContrastiveLearning --> QRDModel["QuestionReferenceDensity Model"]
        end
    end
    
    WebGLMModel --> DeployedSystem["Deployable WebGLM System"]
    QRDModel --> DeployedSystem
```

Sources: [README.md:153-186]()

## Generator Training

The generator component is based on the GLM architecture and is trained using a seq2seq approach.

### Dataset Preparation

To train the generator, you need the WebGLM-QA dataset which contains question-answer pairs with web references.

1. Download the training data:
```bash
python download.py generator-training-data
```

This command downloads and preprocesses the data into a seq2seq format stored in the `./download` directory.

### Training Process

The Generator training follows the seq2seq training process from the GLM repository. WebGLM provides two model sizes:

- WebGLM-2B: A smaller model with 2 billion parameters
- WebGLM-10B: A larger model with 10 billion parameters

For specific training parameters and configuration, refer to the [GLM repository's seq2seq training documentation](https://github.com/THUDM/GLM#train-with-your-own-data).

```mermaid
flowchart LR
    WebGLMQA["WebGLM-QA Dataset"] --> Preprocess["Seq2seq Preprocessing"]
    Preprocess --> GLMTraining["GLM Training Process"]
    GLMTraining --> WebGLMModel["WebGLM Model Checkpoint"]
    
    subgraph "GLM Training Components"
        GLMTraining
        GLMConfig["Training Config:\n- Seq2seq format\n- GLM architecture"]
    end
```

Sources: [README.md:156-168]()

## Retriever Training

The retriever component uses a contrastive learning approach to improve the semantic matching between questions and relevant web references.

### Dataset Preparation

To train the retriever, you need to download the retriever-specific training dataset:

```bash
python download.py retriever-training-data
```

This dataset contains examples with:
- Questions
- Positive references (relevant to the question)
- Negative references (irrelevant to the question)

### QuestionReferenceDensity Model

The core of the retriever is the `QuestionReferenceDensity` model which contains:

1. A question encoder based on Facebook's Contriever model
2. A reference encoder with the same architecture

```mermaid
classDiagram
    class QuestionReferenceDensity {
        +question_encoder: AutoModel
        +reference_encoder: AutoModel
        +mean_pooling(token_embeddings, mask)
        +forward(question, pos, neg)
        +loss(l_pos, l_neg)
        +num_correct(l_pos, l_neg)
        +acc(l_pos, l_neg)
    }
    
    class AutoModel {
        +from_pretrained()
    }
    
    QuestionReferenceDensity --> "1" AutoModel : question_encoder
    QuestionReferenceDensity --> "1" AutoModel : reference_encoder
```

Sources: [train_retriever.py:10-52]()

### Training Process

The retriever training uses a contrastive learning approach:

1. For each question, the model computes embeddings for:
   - The question itself
   - A positive reference (relevant to the question)
   - A negative reference (irrelevant to the question)
   
2. The model is trained to maximize similarity between questions and their positive references while minimizing similarity with negative references.

```mermaid
sequenceDiagram
    participant Q as Question
    participant P as Positive Reference
    participant N as Negative Reference
    participant M as QuestionReferenceDensity Model
    
    Q->>M: Encode question
    P->>M: Encode positive reference
    N->>M: Encode negative reference
    
    M->>M: Calculate similarity scores
    M->>M: Contrastive loss calculation
    M->>M: Backpropagate
    M->>M: Update model parameters
```

Sources: [train_retriever.py:106-134]()

### Training Configuration

The retriever training accepts several configuration parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| max_epoch | 3 | Number of training epochs |
| temp | 0.05 | Temperature for scaling similarity scores |
| train_batch_size | 64 | Batch size for training |
| eval_batch_size | 32 | Batch size for evaluation |
| lr | 1e-6 | Learning rate |
| warmup | 100 | Steps for learning rate warmup |
| save_dir | ./retriever_runs | Directory to save model checkpoints |

To train the retriever, run:

```bash
python train_retriever.py --train_data_dir ./download/retriever-training-data
```

The model checkpoints will be saved in `./retriever_runs` by default, with timestamps for each run.

Sources: [train_retriever.py:135-174]()

## Performance Evaluation

During retriever training, the model's performance is periodically evaluated on a validation set. The primary metric is accuracy, which measures how often the model correctly ranks positive references higher than negative ones.

Training progress is printed at regular intervals:
```
Step xxxx, Loss, Acc: x.xxxxxx, x.xxxxxx
EVALUATION, Acc: x.xxxxxx
```

For detailed evaluation of the complete WebGLM system, see [Evaluation](#4) section.

Sources: [train_retriever.py:87-99](), [train_retriever.py:117-119]()

## Integrating Trained Components

After training both components:

1. The generator checkpoint (WebGLM-2B or WebGLM-10B) is used directly as the core language model
2. The retriever checkpoint is loaded using the `WEBGLM_RETRIEVER_CKPT` environment variable:

```bash
export WEBGLM_RETRIEVER_CKPT=./path/to/retriever-checkpoint
```

This configures the system to use your trained retriever for the content filtering process.

Sources: [README.md:116-121]()

---

# Page: Retriever Training

# Retriever Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [train_retriever.py](train_retriever.py)

</details>



This page documents the training process for the WebGLM retriever component. The retriever is a critical part of the WebGLM system that enhances web search and retrieval capabilities by finding and ranking relevant web content for a given question. For information about the retriever architecture and functionality, see [Retriever](#2.1).

## Overview of Retriever Training

The WebGLM retriever training process uses a contrastive learning approach to train a dual-encoder model that can effectively match questions with relevant web content. The training objective is to bring question embeddings closer to their relevant references (positive examples) while pushing them away from irrelevant ones (negative examples).

```mermaid
flowchart TD
    subgraph "Retriever Training Pipeline"
        TrainingData["Training Data"]
        TrainScript["train_retriever.py"]
        QRDModel["QuestionReferenceDensity Model"]
        CheckpointDir["Retriever Checkpoint"]
        
        TrainingData -->|"(question, positive_reference, negative_reference)"| TrainScript
        TrainScript -->|"Training Process"| QRDModel
        QRDModel -->|"Save Checkpoint"| CheckpointDir
    end
```

Sources: [train_retriever.py:106-133](), [README.md:171-186]()

## Model Architecture

The retriever training uses a model called `QuestionReferenceDensity` which consists of dual encoders based on the Contriever architecture.

```mermaid
classDiagram
    class QuestionReferenceDensity {
        +question_encoder: Contriever
        +reference_encoder: Contriever
        +mean_pooling(token_embeddings, mask)
        +forward(question, pos, neg)
        +loss(l_pos, l_neg)
        +num_correct(l_pos, l_neg)
        +acc(l_pos, l_neg)
    }

    class Contriever {
        "Pre-trained model from facebook/contriever-msmarco"
    }

    QuestionReferenceDensity --> Contriever: "Contains two instances"
```

The model architecture includes:

1. **Dual Encoders**: 
   - Question encoder for embedding questions
   - Reference encoder for embedding web content/references
   - Both initialized from `facebook/contriever-msmarco` pre-trained model

2. **Embedding Process**:
   - Token embeddings are generated for each input
   - Mean pooling is applied to get sentence-level embeddings
   - Embeddings are normalized and scaled by a temperature parameter

3. **Similarity Calculation**:
   - Dot-product similarity between question and positive reference embeddings
   - Dot-product similarity between question and negative reference embeddings
   - Cross-entropy loss is used to maximize similarity with positive references and minimize with negative ones

Sources: [train_retriever.py:10-52]()

## Training Data

The training data consists of triplets containing:
1. A question
2. A positive reference (relevant web content)
3. A negative reference (irrelevant web content)

```mermaid
graph TD
    subgraph "Data Preparation"
        DownloadScript["download.py"]
        TrainingData["retriever-training-data"]
        TrainSet["Train Set"]
        EvalSet["Eval Set"]
        
        DownloadScript -->|"download"| TrainingData
        TrainingData -->|"load_from_disk"| TrainSet
        TrainingData -->|"load_from_disk"| EvalSet
    end
```

To prepare the data:

1. Download the retriever training data using the provided script:
   ```bash
   python download.py retriever-training-data
   ```

2. The data will be saved to `./download/retriever-training-data` by default
3. The training script loads this data using HuggingFace's `load_from_disk` function

Sources: [README.md:171-179](), [train_retriever.py:156-157]()

## Training Process

The training process follows these steps:

```mermaid
sequenceDiagram
    participant TrainLoader as "DataLoader"
    participant Model as "QuestionReferenceDensity"
    participant Optimizer as "AdamW Optimizer"
    participant Scheduler as "WarmupLinearScheduler"
    
    loop For each epoch
        loop For each batch
            TrainLoader->>Model: Provide (question, pos_ref, neg_ref)
            Model->>Model: Calculate embeddings
            Model->>Model: Compute similarity scores
            Model->>Model: Calculate loss
            Model->>Optimizer: Backward pass
            Optimizer->>Model: Update weights
            Scheduler->>Optimizer: Update learning rate
            
            alt Every eval_step
                Model->>Model: Run evaluation
            end
            
            alt Every save_step
                Model->>Model: Save checkpoint
            end
        end
    end
```

The key components of the training process are:

1. **DataLoader**: 
   - Loads batches of data from the dataset
   - Uses a custom collate function to tokenize inputs

2. **Optimizer and Scheduler**:
   - AdamW optimizer with custom learning rate
   - WarmupLinearScheduler for learning rate scheduling

3. **Training Loop**:
   - For each batch, calculate model outputs and loss
   - Perform backpropagation and optimization
   - Update learning rate with scheduler
   - Periodically evaluate and save checkpoints

4. **Evaluation**:
   - Calculate accuracy by checking if positive references have higher similarity scores than negative ones

5. **Checkpointing**:
   - Save the question and reference encoders periodically
   - Checkpoints are saved with both step and epoch information

Sources: [train_retriever.py:106-133](), [train_retriever.py:87-100](), [train_retriever.py:101-104]()

## Command Line Arguments

The training script accepts various command-line arguments to customize the training process:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--max_epoch` | int | 3 | Maximum number of training epochs |
| `--eval_step` | int | 40 | Number of steps between evaluations |
| `--save_step` | int | 40 | Number of steps between saving checkpoints |
| `--print_step` | int | 40 | Number of steps between printing loss info |
| `--device` | str | "cuda" | Device to run training on (cuda/cpu) |
| `--temp` | float | 0.05 | Temperature parameter for scaling embeddings |
| `--train_batch_size` | int | 64 | Batch size for training |
| `--eval_batch_size` | int | 32 | Batch size for evaluation |
| `--lr` | float | 1e-6 | Learning rate for optimizer |
| `--warmup` | int | 100 | Number of warmup steps for scheduler |
| `--total` | int | 1000 | Total number of steps for scheduler |
| `--ratio` | float | 0.0 | Final learning rate ratio for scheduler |
| `--save_dir` | str | "./retriever_runs" | Directory to save checkpoints |
| `--train_data_dir` | str | (Required) | Directory containing training data |

Sources: [train_retriever.py:135-152]()

## Example Usage

To train the retriever with default parameters:

```bash
python train_retriever.py --train_data_dir ./download/retriever-training-data
```

For a more customized training run:

```bash
python train_retriever.py \
    --train_data_dir ./download/retriever-training-data \
    --max_epoch 5 \
    --train_batch_size 32 \
    --lr 2e-6 \
    --save_dir ./my_retriever_checkpoints
```

The training script will:
1. Load the training and evaluation datasets
2. Initialize the model, optimizer, and scheduler
3. Run the training loop for the specified number of epochs
4. Save checkpoints to the specified directory

After training is complete, you'll have a trained retriever model that can be used in the WebGLM system. The checkpoints will include both a question encoder and a reference encoder, which together form the retriever component.

Sources: [train_retriever.py:174](), [README.md:185-186]()

## Using the Trained Retriever

After training, you'll need to set up the environment to use your trained retriever:

1. Export the environment variable pointing to your retriever checkpoint:
   ```bash
   export WEBGLM_RETRIEVER_CKPT=./retriever_runs/[timestamp]/step-[step]
   ```

2. The trained retriever can now be used with the WebGLM system as described in [Usage](#3).

The model's question encoder will be used to encode user queries, while the reference encoder will be used to encode web content. The similarity between these encodings determines which content is most relevant to the user's question.

Sources: [README.md:121]()

## Performance Monitoring

During training, you can monitor the model's performance through:

1. Loss values printed at regular intervals (controlled by `--print_step`)
2. Accuracy metrics during evaluation (controlled by `--eval_step`)

The primary metric for retriever performance is accuracy, which measures the percentage of cases where positive references receive higher similarity scores than negative ones.

You can use these metrics to determine when the model has converged or if adjustments to hyperparameters are needed.

Sources: [train_retriever.py:118](), [train_retriever.py:99]()

---

# Page: Generator Training

# Generator Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document describes the process of training the Generator component in WebGLM. The Generator produces human-like responses based on retrieved web content. For information about training the Retriever component, see [Retriever Training](#4.1).

## Purpose and Scope

The Generator is a key component of WebGLM responsible for producing human-like answers by leveraging web content retrieved by the Retriever component. This document explains how to prepare training data for the Generator and how to execute the training process. It focuses specifically on the bootstrapped Generator component, not on the Retriever or Scorer components.

## Overview of Generator in WebGLM

The Generator sits between the Retriever and Scorer components in the WebGLM pipeline. It receives a question and relevant web references from the Retriever, then generates a comprehensive answer that attempts to address the question using the provided web content.

```mermaid
graph TD
    User([User]) --> |"Question"| Interface
    
    subgraph "WebGLM System"
        Retriever["LLM-augmented Retriever"]
        Generator["Bootstrapped Generator"]
        Scorer["Human Preference-aware Scorer"]
    end
    
    Interface --> Retriever
    Retriever --> |"Web References"| Generator
    Generator --> |"Generated Response"| Scorer
    Scorer --> |"Final Answer"| Interface
    Interface --> |"Final Answer"| User
```

WebGLM provides two variants of the Generator model:
- **WebGLM-2B**: A 2-billion parameter model
- **WebGLM-10B**: A 10-billion parameter model

Both are based on the General Language Model (GLM) architecture and are specifically fine-tuned for web-enhanced question answering.

Sources:
- [README.md:50-58]()
- [README.md:3]()

## Data Preparation

### Downloading WebGLM-QA Dataset

The first step in training the Generator is to obtain the WebGLM-QA dataset, which contains question-answer pairs with supporting web references. This dataset is used to train the model to generate accurate and coherent responses based on web content.

To download and prepare the dataset:

```bash
python download.py generator-training-data
```

This command:
1. Downloads the WebGLM-QA dataset from Tsinghua Cloud
2. Automatically preprocesses the data into a sequence-to-sequence format suitable for training
3. Stores the processed data in the `./download` directory, ready for immediate use

```mermaid
graph TD
    DownloadPy["download.py"] --> |"Executes with argument"| DownloadArg["generator-training-data"]
    DownloadArg --> DownloadFunc["Download function"]
    DownloadFunc --> |"Fetches from"| TsinghuaCloud["Tsinghua Cloud\nWebGLM-QA dataset"]
    TsinghuaCloud --> |"Raw data"| Preprocessing["Automatic preprocessing"]
    Preprocessing --> |"Converts to"| Seq2SeqData["Seq2seq format data"]
    Seq2SeqData --> |"Stored in"| DownloadDir["./download directory"]
```

The preprocessed data is formatted for sequence-to-sequence training, making it compatible with the training procedures of the GLM model architecture.

Sources:
- [README.md:156-161]()

## Training Process

### Training Methodology

After preparing the data, the next step is to train the Generator model. The training follows a sequence-to-sequence (seq2seq) approach used in the GLM architecture. This involves fine-tuning a pre-trained GLM model on the WebGLM-QA dataset.

```mermaid
graph LR
    Data["./download/\nWebGLM-QA data"] --> GLMTraining["GLM seq2seq Training"]
    PretrainedModel["Pre-trained GLM model"] --> GLMTraining
    GLMTraining --> |"Creates"| TrainedModels["Trained Generator Models"]
    TrainedModels --> |"2B parameters"| WebGLM2B["THUDM/WebGLM-2B"]
    TrainedModels --> |"10B parameters"| WebGLM10B["THUDM/WebGLM-10B"]
```

The WebGLM repository does not include specific training scripts for the Generator. Instead, it refers users to the GLM repository for detailed seq2seq training instructions.

For detailed instructions on training with your own data, refer to the GLM repository's documentation on seq2seq training.

Sources:
- [README.md:166-168]()

## Using Trained Generator Models

Once trained, the Generator models can be used in the WebGLM system through two interfaces:

### Command Line Interface

To use the WebGLM-2B model via the command-line interface:

```bash
python cli_demo.py -w THUDM/WebGLM-2B
```

To use the larger WebGLM-10B model:

```bash
python cli_demo.py
```

### Web Service

To run WebGLM as a web service with the WebGLM-2B model:

```bash
python web_demo.py -w THUDM/WebGLM-2B
```

In both interfaces, the system follows the same workflow:
1. User inputs a question
2. Retriever component searches and finds relevant web content
3. Generator produces a response based on the question and web content
4. Scorer evaluates the quality of the response
5. Final answer is returned to the user

```mermaid
sequenceDiagram
    participant User
    participant Interface as "cli_demo.py/web_demo.py"
    participant Retriever
    participant Generator as "WebGLM-2B/10B Generator"
    participant Scorer
    
    User->>Interface: Input question
    Interface->>Retriever: Forward question
    Retriever->>Retriever: Search web
    Retriever->>Retriever: Fetch content
    Retriever->>Retriever: Extract text
    Retriever->>Generator: Question + Web references
    Generator->>Generator: Generate response
    Generator->>Scorer: Forward response
    Scorer->>Scorer: Evaluate quality
    Scorer->>Interface: Return final answer
    Interface->>User: Display answer
```

Sources:
- [README.md:128-140]()

## Evaluation

The trained Generator can be evaluated on standard question-answering datasets using provided script files:

```bash
# Evaluate on TriviaQA
bash scripts/triviaqa.sh
```

Similar scripts are available for WebQuestions and NQ Open datasets. These scripts evaluate the model's performance on established benchmarks, providing metrics on the quality of the generated responses.

Sources:
- [README.md:188-194]()

## Performance Considerations

Training the Generator models requires substantial computational resources:
- WebGLM-2B training requires at least one high-end GPU with sufficient VRAM
- WebGLM-10B training requires multiple GPUs or specialized hardware

The quality of the trained Generator depends significantly on:
1. The quality and diversity of the WebGLM-QA dataset
2. The hyperparameters used during training
3. The size of the base model (2B vs 10B parameters)

This wiki page provides an overview of the Generator Training process in WebGLM. By following these instructions, you can train your own Generator model or use the pre-trained models provided by the authors.

---

# Page: Legal Information

# Legal Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [MODEL_LICENSE](MODEL_LICENSE)

</details>



## Overview

This document outlines the dual licensing framework governing the WebGLM repository. Understanding these legal constraints is essential for developers and researchers who intend to use, modify, or distribute any part of the WebGLM system.

WebGLM employs two separate licenses:
1. Apache License 2.0 for the source code
2. Custom Non-Commercial License for the model parameters and data

Sources: [LICENSE](), [MODEL_LICENSE]()

## Licensing Architecture

The following diagram illustrates the dual licensing structure applied to different components of the WebGLM system:

```mermaid
graph TD
    WebGLM["WebGLM Repository"] --> CodeBase["Source Code Components"]
    WebGLM --> ModelArtifacts["Model Artifacts"]
    
    CodeBase --> ApacheLicense["Apache License 2.0<br>LICENSE file"]
    ModelArtifacts --> CustomLicense["Custom Non-Commercial License<br>MODEL_LICENSE file"]
    
    CodeBase --> CodeComponents["Components:
      - webglm/retriever/*
      - webglm/generator/*
      - webglm/scorer/*
      - webglm/utils/*
      - cli_demo.py
      - web_demo.py
      - train scripts"]
    
    ModelArtifacts --> ModelComponents["Components:
      - WebGLM-2B model
      - WebGLM-10B model
      - Model weights
      - WebGLM-QA dataset"]
```

Sources: [LICENSE](), [MODEL_LICENSE]()

## Source Code License (Apache 2.0)

The source code of WebGLM is licensed under the Apache License 2.0, which is a permissive open-source license.

### License Scope and Components

The Apache License 2.0 applies to all software code in the repository, including:

| Component | Path | Purpose |
|-----------|------|---------|
| Retriever | `webglm/retriever/` | Web content retrieval and processing |
| Generator | `webglm/generator/` | Response generation using LLM |
| Scorer | `webglm/scorer/` | Response quality evaluation |
| Interfaces | `cli_demo.py`, `web_demo.py` | User interaction interfaces |
| Training | `train_*.py` | Training scripts for system components |
| Utilities | `webglm/utils/` | Shared utility functions |

### Key Apache 2.0 Terms

```mermaid
graph TD
    ApacheLicense["Apache License 2.0"]
    
    ApacheLicense --> Permissions["Permissions:
      - Commercial use
      - Modification
      - Distribution
      - Patent use
      - Private use"]
    
    ApacheLicense --> Conditions["Conditions:
      - License and copyright notice
      - State changes
      - No trademark use"]
    
    ApacheLicense --> Limitations["Limitations:
      - No warranty
      - No liability"]
```

Sources: [LICENSE:66-164]()

## Model License (Custom Non-Commercial)

The WebGLM model parameters, trained weights, and associated data are covered by a custom non-commercial license that is significantly more restrictive than the Apache License.

### License Scope and Components

The custom non-commercial license applies specifically to:

| Component | Description | Restriction |
|-----------|-------------|-------------|
| Model Parameters | Neural network parameters | Non-commercial use only |
| WebGLM-2B | 2 billion parameter model | Non-commercial use only |
| WebGLM-10B | 10 billion parameter model | Non-commercial use only |
| Training Data | WebGLM-QA dataset | Non-commercial use only |

### Key Custom License Terms

```mermaid
graph TD
    CustomLicense["Custom Model License"]
    
    CustomLicense --> Scope["License Scope:
      - WebGLM model parameters
      - Training data"]
    
    CustomLicense --> Permitted["Permitted Use:
      - Non-commercial research only"]
    
    CustomLicense --> Prohibited["Prohibited Use:
      - Commercial purposes
      - Military applications
      - National security threats
      - Illegal purposes"]
    
    CustomLicense --> Legal["Legal Framework:
      - PRC Law
      - Haidian District Court"]
```

Sources: [MODEL_LICENSE:9-17](), [MODEL_LICENSE:27-29]()

## License Boundaries in System Architecture

The following diagram illustrates how the dual licensing applies to different components in the WebGLM system architecture:

```mermaid
graph TD
    User(["User"]) --> Interface
    
    subgraph "Apache License 2.0"
        Interface["User Interfaces<br>cli_demo.py, web_demo.py"]
        Retriever["LLM-augmented Retriever<br>webglm/retriever/*"]
        Generator["Bootstrapped Generator<br>webglm/generator/*"]
        Scorer["Human Preference-aware Scorer<br>webglm/scorer/*"]
    end
    
    subgraph "Custom Non-Commercial License"
        ModelParams["WebGLM Model Parameters"]
        TrainedWeights["Pre-trained Weights"]
    end
    
    Interface --> Retriever
    Interface --> Generator
    Interface --> Scorer
    
    Generator --> ModelParams
    Generator --> TrainedWeights
```

Sources: [LICENSE](), [MODEL_LICENSE]()

## Compliance Requirements

### For Source Code (Apache 2.0)

When working with the source code:

1. Include the Apache License 2.0 text with any distribution
2. Maintain all copyright notices (Hanyu Lai, Hao Yu, Xiao Liu)
3. Document any significant modifications
4. No trademark rights are granted

Sources: [LICENSE:89-128]()

### For Model Components (Custom License)

When working with the model:

1. Use only for non-commercial research purposes
2. Do not use for commercial, military, or illegal purposes
3. Do not use in ways that may "undermine China's national security and national unity"
4. No warranties or liability protection is provided

Sources: [MODEL_LICENSE:9-25]()

## Integration Considerations

The restrictive nature of the model license affects how WebGLM can be integrated with other systems:

| Integration Scenario | Compatibility |
|----------------------|---------------|
| Using WebGLM code with your own models | Compatible with commercial use |
| Using WebGLM models in any system | Non-commercial research only |
| Modifying WebGLM code | Compatible (must comply with Apache 2.0) |
| Training new models using WebGLM architecture | Compatible |
| Distributing WebGLM model weights | Restricted to non-commercial context |
| Complete WebGLM system (code + models) | Non-commercial research only |

Sources: [LICENSE](), [MODEL_LICENSE]()

## Use Case Examples

The following table illustrates practical examples of allowed and prohibited uses:

| Use Case | Allowed? | Explanation |
|----------|----------|-------------|
| Academic research project | Yes | Non-commercial research is permitted |
| Educational demonstrations | Yes | Educational use is non-commercial |
| Commercial web service | No | Using the model commercially is prohibited |
| Military applications | No | Explicitly prohibited by model license |
| Modified code with different models | Yes | Source code can be used commercially |
| Personal non-profit projects | Yes | Non-commercial use is permitted |

Sources: [MODEL_LICENSE:9-17]()

## Governing Law and Dispute Resolution

Any dispute arising from the model license is subject to:
- Laws of the People's Republic of China
- Jurisdiction of the Haidian District People's Court in Beijing

Source: [MODEL_LICENSE:27-29]()

## Disclaimer

Both licenses explicitly disclaim warranties and limit liability. The WebGLM system and models are provided "AS IS" without any warranty of any kind.

Sources: [LICENSE:143-164](), [MODEL_LICENSE:19-25]()

## Further Considerations

For specific legal questions regarding usage or redistribution:
1. Consult the full license texts in the repository
2. Seek independent legal advice for specific use cases
3. Note that the model license states it is "subject to update to a more comprehensive version"

Sources: [LICENSE](), [MODEL_LICENSE:31]()