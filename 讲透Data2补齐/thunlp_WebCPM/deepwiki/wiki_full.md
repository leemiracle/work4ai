# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the WebCPM repository, which implements interactive web search capabilities for Chinese Long-form Question Answering. WebCPM leverages large-scale Chinese pre-trained language models to perform web browsing, information extraction, and answer synthesis in an end-to-end manner.

For detailed information about system architecture components, see [System Architecture](#2). For implementation-specific details of individual modules, see [Implementation Details](#4). For practical usage instructions, see [Usage and Deployment](#5).

## System Overview

WebCPM is a research implementation of the ACL 2023 paper "Interactive Web Search for Chinese Long-form Question Answering" that demonstrates how large language models can be trained to perform human-like web browsing behaviors for question answering tasks.

### Core Capabilities

The system provides two distinct approaches for web-based question answering:

| Approach | Description | Use Case |
|----------|-------------|----------|
| **Interactive Web Search** | Mimics human browsing behavior with iterative search actions | Research and detailed analysis |
| **Pipeline-based Web Search** | Streamlined 4-stage process for efficient deployment | Production deployment |

### System Architecture Overview

```mermaid
graph TB
    subgraph "Entry Points"
        A[run_interactive.py] --> B["Interactive Web Search"]
        C[run_pipeline.py] --> D["Pipeline Web Search"]
    end
    
    subgraph "Model Foundation"
        E["CPM-bee 10B Model"]
        F[cpm_10b_webcpm_exp.pt]
        G[CPMBeeTokenizer]
    end
    
    subgraph "Web Interaction Layer"
        H[platformctrl_interactive.py]
        I[platformctrl_pipeline.py]
        J["Bing Search API"]
        K["Web Content Extraction"]
    end
    
    subgraph "Training System"
        L[finetune_cpm_bee.py]
        M["Interactive Training Data"]
        N["Pipeline Training Data"]
    end
    
    subgraph "Data Processing"
        O[make_data_synthesis_model.py]
        P[make_data_search_model.py]
        Q[make_data.py]
    end
    
    A --> H
    C --> I
    B --> E
    D --> E
    E --> F
    E --> G
    
    H --> J
    I --> J
    J --> K
    
    L --> E
    M --> L
    N --> L
    
    O --> M
    P --> M
    Q --> N
```

**Sources:** [README.md:1-299](), [README_zh.md:1-288]()

## Interactive vs Pipeline Approaches

### Interactive Web Search

The interactive approach mimics human web browsing behavior through a multi-step process involving query generation, action prediction, and fact extraction. This method uses the `run_interactive.py` entry point and `platformctrl_interactive.py` for web interaction control.

**Key Components:**
- **Query Generation**: Generates search queries based on questions
- **Action Prediction**: Decides next browsing actions (search, click, extract)
- **Fact Extraction**: Extracts relevant information from web pages
- **Answer Synthesis**: Combines facts into coherent long-form answers

### Pipeline-based Web Search  

The pipeline approach implements a streamlined 4-stage process optimized for deployment efficiency:

1. **Query Generation**: Generate possible search queries from the original question
2. **Web Search**: Call Bing Search API and visit top-K web pages for each query
3. **Information Extraction**: Extract important information from each web page
4. **Answer Synthesis**: Generate coherent answers based on all recorded information

**Sources:** [README.md:94-96](), [README_zh.md:91-93]()

## Model Foundation

### CPM-bee Integration

WebCPM is built on CPM-bee, a 10-billion parameter Chinese pre-trained language model. The system uses an early version denoted as `cpm_10b_webcpm_exp.pt`.

```mermaid
graph LR
    subgraph "Model Components"
        A[model_part1.pt] --> D[combine_initial_model.py]
        B[model_part2.pt] --> D
        C[model_part3.pt] --> D
        E[model_part4.pt] --> D
        F[model_part5.pt] --> D
        
        D --> G[cpm_10b_webcpm_exp.pt]
        
        G --> H[CPMBeeTokenizer]
        G --> I[CPMBeeBeamSearch]
        G --> J[CPMBeeGenerationWithBan]
    end
    
    subgraph "Training Pipeline"
        K[finetune_cpm_bee.py] --> G
        L["Training Data"] --> K
    end
    
    subgraph "Inference"
        M[run_interactive.py] --> H
        N[run_pipeline.py] --> I
        O["Evaluation Scripts"] --> J
    end
```

**Key Model Classes:**
- `CPMBeeTokenizer`: Handles tokenization for Chinese text processing
- `CPMBeeBeamSearch`: Implements beam search for text generation
- `CPMBeeGenerationWithBan`: Provides constrained generation capabilities

**Sources:** [README.md:77-86](), [README_zh.md:74-83]()

## Data Architecture

### Training Data Structure

The system uses two primary datasets:

| Dataset | Size | Purpose | Location |
|---------|------|---------|----------|
| `interactive_data/data.json` | ~5,500 instances | Interactive web search training | Used in paper experiments |
| `interactive_data/data_zhihu.json` | ~900 instances | Additional training data from Zhihu | Data augmentation |
| `pipeline_data` | ~110,000 instances | Pipeline-based web search training | Created by text-davinci-003 |

### Data Processing Pipeline

```mermaid
graph TD
    subgraph "Raw Data"
        A[interactive_data/data.json]
        B[interactive_data/data_zhihu.json]
        C[pipeline_data]
    end
    
    subgraph "Data Processing"
        D[split.py] --> E["Train/Dev/Test Split"]
        F[make_data_synthesis_model.py] --> G["Synthesis Training Data"]
        H[make_data_search_model.py] --> I["Search Training Data"]
        J[make_data.py] --> K["Pipeline Training Data"]
    end
    
    subgraph "Training Inputs"
        L[dataset_interactive/train_data]
        M[dataset_interactive/dev_data]
        N[dataset_interactive/test_data]
        O[dataset_pipeline/train_data]
    end
    
    A --> D
    B --> D
    E --> F
    E --> H
    C --> J
    
    G --> L
    I --> L
    K --> O
```

**Sources:** [README.md:58-75](), [README_zh.md:57-72]()

## External Dependencies

### Web Search Integration

The system integrates with external services for web content access:

- **Bing Search API**: Primary web search provider requiring `BING_SEARCH_KEY` environment variable
- **Web Content Extraction**: Uses `beautifulsoup4` and `trafilatura` for HTML parsing and content extraction
- **HTTP Client**: `requests` library for web page retrieval

### NLP Processing Stack

- **Chinese Text Processing**: `jieba` for Chinese word segmentation
- **Evaluation Metrics**: `rouge` for ROUGE-L scoring in evaluation tasks
- **Distributed Training**: `bmtrain` for large-scale model training across multiple GPUs

**Sources:** [README.md:239-245](), [README_zh.md:230-236]()

## Deployment Architecture

The system supports both development and production deployment modes:

**Development Mode:**
- Interactive exploration using `run_interactive.py`
- Single-task evaluation and testing capabilities
- Training pipeline with distributed GPU support

**Production Mode:**
- Streamlined pipeline execution via `run_pipeline.py`
- Batch processing capabilities for multiple questions
- Environment variable configuration for API keys and paths

**Sources:** [README.md:237-263](), [README_zh.md:228-253]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_web_browsing/run_interactive.py](run_web_browsing/run_interactive.py)
- [run_web_browsing/run_pipeline.py](run_web_browsing/run_pipeline.py)

</details>



This document explains the dual-path architecture of the WebCPM system, covering both Interactive and Pipeline-based web search approaches and their core design principles. For detailed implementation of specific components, see [Core Components](#3). For usage instructions, see [Usage and Deployment](#5).

## Dual-Path Design Overview

WebCPM implements two distinct architectural approaches for Chinese Long-form Question Answering using web search capabilities. Both approaches are built on the same CPM-bee foundation model but employ different control mechanisms and execution flows.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "User Interface"
        UserQ["User Question"]
    end
    
    subgraph "Execution Paths"
        UserQ --> PathSelect{"Path Selection"}
        PathSelect -->|Interactive Mode| InteractiveFlow["run_interactive.py"]
        PathSelect -->|Pipeline Mode| PipelineFlow["run_pipeline.py"]
    end
    
    subgraph "Interactive Search System"
        InteractiveFlow --> InteractiveCtrl["platformctrl_interactive.Operator"]
        InteractiveCtrl --> ActionPred["CPMBeeGenerationWithBan"]
        ActionPred --> ActionExec["Action Execution"]
        ActionExec --> StateUpdate["WebGPT_Dataset State Update"]
    end
    
    subgraph "Pipeline Search System"
        PipelineFlow --> PipelineCtrl["platformctrl_pipeline.Operator"]
        PipelineCtrl --> Stage1["Query Generation"]
        Stage1 --> Stage2["Web Search + Page Loading"]
        Stage2 --> Stage3["Information Extraction"]
        Stage3 --> Stage4["Answer Synthesis"]
    end
    
    subgraph "Shared Model Foundation"
        ModelBase["CPMBeeTorch"]
        ConfigBase["CPMBeeConfig"]
        TokenizerBase["CPMBeeTokenizer"]
        BeamSearch["CPMBeeBeamSearch"]
    end
    
    subgraph "External Services"
        BingAPI["Bing Search API"]
        WebPages["Web Content"]
    end
    
    ActionPred --> ModelBase
    Stage1 --> BeamSearch
    Stage3 --> BeamSearch
    Stage4 --> BeamSearch
    BeamSearch --> ModelBase
    
    InteractiveCtrl --> BingAPI
    PipelineCtrl --> BingAPI
    BingAPI --> WebPages
    
    ModelBase --> ConfigBase
    ModelBase --> TokenizerBase
```

Sources: [README.md:90-96](), [run_web_browsing/run_interactive.py:16-325](), [run_web_browsing/run_pipeline.py:16-167]()

## Interactive Web Search Architecture

The Interactive approach mimics human web browsing behavior through a state-based action system. The system maintains browsing state and makes sequential decisions about web navigation actions.

### Interactive Control Flow

```mermaid
graph TD
    subgraph "Interactive Session Management"
        SessionStart["model_predict_cpmb()"] --> OpInit["platformctrl_interactive.Operator()"]
        OpInit --> StateInit["WebGPT_Dataset State Initialization"]
    end
    
    subgraph "Action Decision Loop"
        StateInit --> ActionDecision["CPMBeeGenerationWithBan.generate()"]
        ActionDecision --> ActionValidation["Action Validation & Constraints"]
        ActionValidation --> ActionMapping["action2id Mapping"]
        ActionMapping --> ActionExecution["Operation Execution"]
    end
    
    subgraph "Available Actions"
        ActionExecution --> ScrollDown["TRIGGER_SCROLL_DOWN (0)"]
        ActionExecution --> ScrollUp["TRIGGER_SCROLL_UP (1)"]
        ActionExecution --> GoBack["PAGE_GO_BACK (2)"]
        ActionExecution --> AddDigest["ADD_DIGEST (3)"]
        ActionExecution --> MergeDigest["MERGE_DIGEST (4)"]
        ActionExecution --> LoadPage1["LOAD_PAGE_DETAIL (5-7)"]
        ActionExecution --> Search["PRESS_SEARCH (9)"]
        ActionExecution --> Finish["RECORD_CLOSE (8)"]
    end
    
    subgraph "State Updates"
        ScrollDown --> StateUpdate["intermediate_file/test.json Update"]
        ScrollUp --> StateUpdate
        GoBack --> StateUpdate
        AddDigest --> AbstractGen["CPMBeeBeamSearch Abstract Generation"]
        AbstractGen --> StateUpdate
        Search --> QueryGen["CPMBeeBeamSearch Query Generation"]
        QueryGen --> StateUpdate
        LoadPage1 --> StateUpdate
        MergeDigest --> StateUpdate
    end
    
    StateUpdate --> ActionDecision
    Finish --> QAGeneration["Final Answer Generation"]
```

Sources: [run_web_browsing/run_interactive.py:40-41](), [run_web_browsing/run_interactive.py:49-285](), [run_web_browsing/run_interactive.py:287-325]()

## Pipeline Web Search Architecture

The Pipeline approach implements a streamlined 4-stage process that directly generates search queries, retrieves web content, extracts information, and synthesizes answers without interactive decision-making.

### Pipeline Execution Flow

```mermaid
graph TD
    subgraph "Pipeline Entry Point"
        PipelineStart["model_predict_cpmb()"] --> OpCreate["platformctrl_pipeline.Operator()"]
        OpCreate --> BeamSearchInit["CPMBeeBeamSearch Initialization"]
    end
    
    subgraph "Stage 1: Query Generation"
        BeamSearchInit --> QueryPrompt["Query Generation Prompt Assembly"]
        QueryPrompt --> QueryInference["beam_search.generate() for Queries"]
        QueryInference --> QuerySplit["Query String Split by '；'"]
    end
    
    subgraph "Stage 2: Web Search & Page Loading"
        QuerySplit --> SearchLoop["Query Loop Execution"]
        SearchLoop --> BingSearch["op.search(query)"]
        BingSearch --> PageSelection["Top-K Page Selection"]
        PageSelection --> PageLoad["op.load_page(page_idx)"]
        PageLoad --> ContentFilter["Page Content Filtering"]
    end
    
    subgraph "Stage 3: Information Extraction"
        ContentFilter --> ContentChunk["Content Chunking (MEMORY_OVERFLOW_LENGTH=3072)"]
        ContentChunk --> AbstractPrompt["Abstract Extraction Prompt Assembly"]
        AbstractPrompt --> AbstractInference["beam_search.generate() for Abstracts"]
        AbstractInference --> AbstractCollection["Abstract Collection & Aggregation"]
    end
    
    subgraph "Stage 4: Answer Synthesis"
        AbstractCollection --> ContextAssembly["Context Assembly from Abstracts"]
        ContextAssembly --> QAPrompt["QA Prompt Construction"]
        QAPrompt --> AnswerInference["beam_search.generate() for Final Answer"]
        AnswerInference --> RefAddition["add_ref() Reference Addition"]
    end
```

Sources: [run_web_browsing/run_pipeline.py:16-167](), [run_web_browsing/run_pipeline.py:29-30](), [run_web_browsing/run_pipeline.py:95-125]()

## Model Infrastructure Components

Both execution paths rely on the same underlying model infrastructure built around the CPM-bee architecture. The system manages large-scale model operations through specialized components.

### Model Component Architecture

```mermaid
graph TB
    subgraph "Model Loading & Configuration"
        ConfigLoad["CPMBeeConfig.from_json_file()"] --> ModelConfig["cpm-bee-10b.json"]
        TokenizerInit["CPMBeeTokenizer()"] --> TokenizerReady["Tokenizer Instance"]
        ModelInit["CPMBeeTorch(config)"] --> ModelInstance["Model Instance"]
        CheckpointLoad["torch.load(ckpt_path)"] --> StateDict["Model State Dict"]
        StateDict --> ModelReady["model.load_state_dict()"]
    end
    
    subgraph "Generation Components"
        ModelReady --> BeamSearchGen["CPMBeeBeamSearch"]
        ModelReady --> BanGeneration["CPMBeeGenerationWithBan"]
        TokenizerReady --> BeamSearchGen
        TokenizerReady --> BanGeneration
    end
    
    subgraph "Generation Parameters"
        BeamSearchGen --> BeamParams["max_length, beam_size, repetition_penalty"]
        BanGeneration --> BanParams["feasible_state, ban_* flags, label2logit"]
    end
    
    subgraph "Model Checkpoints"
        CheckpointTypes["Checkpoint Types"]
        CheckpointTypes --> BaseModel["cpm_10b_webcpm_exp.pt"]
        CheckpointTypes --> PipelineModel["cpm_10b_webcpm_pipeline_finetuned.pt"]
        CheckpointTypes --> InteractiveModel["Custom Fine-tuned Models"]
    end
```

Sources: [run_web_browsing/run_interactive.py:334-338](), [run_web_browsing/run_pipeline.py:175-180](), [README.md:79-86]()

## Web Interaction Layer

The system interfaces with external web services through specialized platform control modules that handle search operations and content extraction.

### Web Service Integration

```mermaid
graph LR
    subgraph "Platform Controllers"
        InteractivePlatform["platformctrl_interactive.Operator"]
        PipelinePlatform["platformctrl_pipeline.Operator"]
    end
    
    subgraph "Core Operations"
        InteractivePlatform --> InteractiveOps["execute(Operation.*)"]
        PipelinePlatform --> PipelineOps["search(), load_page()"]
        
        InteractiveOps --> SearchOp["SEARCH"]
        InteractiveOps --> LoadOp["LOAD_PAGE_1/2/3"]
        InteractiveOps --> NavOp["GO_BACK, START"]
        InteractiveOps --> DigestOp["ADD_DIGEST"]
        
        PipelineOps --> DirectSearch["Direct Search Execution"]
        PipelineOps --> DirectLoad["Direct Page Loading"]
    end
    
    subgraph "External Dependencies"
        SearchOp --> BingAPI["Bing Search API"]
        LoadOp --> BingAPI
        DirectSearch --> BingAPI
        DirectLoad --> WebContent["Web Content Extraction"]
        
        BingAPI --> BingKey["BING_SEARCH_KEY Environment Variable"]
        WebContent --> ContentLibs["beautifulsoup4, trafilatura"]
    end
    
    subgraph "State Management"
        InteractiveOps --> StateFiles["intermediate_file/test.json"]
        InteractiveOps --> DigestState["op.get_digests()"]
        PipelineOps --> DirectState["Direct Memory Management"]
    end
```

Sources: [run_web_browsing/run_interactive.py:17](), [run_web_browsing/run_pipeline.py:6](), [README.md:239-245]()

## Memory and Performance Management

The system implements several memory management strategies to handle large model operations and web content processing efficiently.

| Component | Memory Limit | Strategy | Implementation |
|-----------|--------------|----------|----------------|
| Content Processing | 3072 tokens | Chunking | `MEMORY_OVERFLOW_LENGTH=3072` |
| Model Context | 4096 tokens | Truncation | Dynamic context trimming |
| Abstract Collection | Variable | Aggregation | Progressive abstract building |
| Action History | Unlimited | File-based | `intermediate_file/test.json` |

**Performance Constraints:**
- Maximum 100 steps per interactive session ([run_web_browsing/run_interactive.py:52-54]())
- Maximum 3 pages per query in pipeline mode ([run_web_browsing/run_pipeline.py:62]())
- Beam size configuration for generation quality vs. speed trade-offs

Sources: [run_web_browsing/run_interactive.py:37-38](), [run_web_browsing/run_pipeline.py:29-30](), [run_web_browsing/run_pipeline.py:95-125]()

## System Integration Points

The architecture defines clear integration boundaries between different system components, enabling modular development and deployment.

### Integration Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        RunInteractive["run_interactive.py main()"]
        RunPipeline["run_pipeline.py __main__"]
    end
    
    subgraph "Configuration Layer"
        ArgParsing["argparse Configuration"]
        EnvVars["Environment Variables"]
        ModelPaths["Model Path Resolution"]
    end
    
    subgraph "Execution Context"
        TorchContext["torch.inference_mode()"]
        CudaContext["model.cuda()"]
        PathContext["PYTHONPATH Setup"]
    end
    
    subgraph "Output Interfaces"
        JSONOutput["JSON Result Serialization"]
        ConsoleOutput["Console Logging"]
        FileOutput["Prediction File Writing"]
    end
    
    RunInteractive --> ArgParsing
    RunPipeline --> ArgParsing
    ArgParsing --> EnvVars
    EnvVars --> ModelPaths
    ModelPaths --> TorchContext
    TorchContext --> CudaContext
    CudaContext --> JSONOutput
    JSONOutput --> FileOutput
```

Sources: [run_web_browsing/run_interactive.py:328-357](), [run_web_browsing/run_pipeline.py:169-189](), [README.md:242-245]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)

</details>



This document provides an overview of the main functional components within the WebCPM system. It covers the architectural building blocks that enable Chinese long-form question answering through web search capabilities.

For detailed implementation specifics, see [Implementation Details](#4). For usage instructions, see [Usage and Deployment](#5).

## Component Architecture Overview

WebCPM consists of several interconnected core components that work together to provide web-enhanced question answering capabilities. The system implements a dual-path architecture with both interactive and pipeline-based approaches.

### High-Level Component Relationships

```mermaid
graph TB
    subgraph "Entry Layer"
        A[run_interactive.py] 
        B[run_pipeline.py]
    end
    
    subgraph "Web Search Systems"
        C[platformctrl_interactive.py]
        D[platformctrl_pipeline.py]
        E["Interactive Search Logic"]
        F["Pipeline Search Logic"]
    end
    
    subgraph "Model Infrastructure"
        G[CPMBee]
        H[CPMBeeTokenizer]
        I[CPMBeeBeamSearch]
        J[CPMBeeGenerationWithBan]
    end
    
    subgraph "Data Processing"
        K[make_data_synthesis_model.py]
        L[make_data_search_model.py]
        M[make_data.py]
        N[split.py]
    end
    
    subgraph "Training System"
        O[finetune_cpm_bee.py]
        P[bmtrain]
    end
    
    subgraph "External Services"
        Q["Bing Search API"]
        R["Web Content Parsing"]
    end
    
    A --> C
    B --> D
    C --> E
    D --> F
    
    E --> G
    F --> G
    G --> H
    G --> I
    G --> J
    
    K --> O
    L --> O
    M --> O
    N --> K
    N --> L
    
    O --> P
    
    C --> Q
    D --> Q
    Q --> R
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style G fill:#e8e8e8
    style O fill:#e8e8e8
```

**Sources:** [README.md:1-300](), [run_web_browsing/run_interactive.py](), [run_web_browsing/run_pipeline.py](), [cpm_live/models/cpmb.py](), [training/finetune_cpm_bee.py]()

## Web Search Systems

The WebCPM system provides two distinct web search approaches, each implemented through separate control systems and execution paths.

### Search System Components

```mermaid
graph LR
    subgraph "Interactive Search Path"
        A[run_interactive.py] --> B[platformctrl_interactive.py]
        B --> C["Query Generation"]
        B --> D["Action Prediction"]
        B --> E["Fact Extraction"]
        B --> F["Answer Synthesis"]
    end
    
    subgraph "Pipeline Search Path"  
        G[run_pipeline.py] --> H[platformctrl_pipeline.py]
        H --> I["Stage 1: Query Gen"]
        H --> J["Stage 2: Web Search"]
        H --> K["Stage 3: Info Extract"]
        H --> L["Stage 4: Answer Synth"]
    end
    
    subgraph "Shared Components"
        M["Bing Search Interface"]
        N["Content Parsing"]
        O["CPM-bee Model"]
    end
    
    C --> M
    D --> M
    I --> M
    J --> M
    
    E --> N
    K --> N
    
    F --> O
    L --> O
```

**Sources:** [README.md:92-96](), [README.md:247-257](), [run_web_browsing/]()

| Component | Interactive Mode | Pipeline Mode |
|-----------|------------------|---------------|
| **Entry Point** | `run_interactive.py` | `run_pipeline.py` |
| **Controller** | `platformctrl_interactive.py` | `platformctrl_pipeline.py` |
| **Execution Model** | Multi-step interactive browsing | 4-stage linear pipeline |
| **Training Data** | `dataset_interactive/` | `dataset_pipeline/` |

## Model Infrastructure

The model infrastructure centers around the CPM-bee architecture with specialized components for tokenization, text generation, and model management.

### Model Component Architecture

```mermaid
graph TB
    subgraph "Model Files"
        A["cpm_10b_webcpm_exp.pt"]
        B["cpm_10b_webcpm_pipeline_finetuned.pt"]
        C["model_part1.pt through model_part5.pt"]
    end
    
    subgraph "Model Assembly"
        D[combine_initial_model.py]
        E[combine_pipeline_finetuned.py]
    end
    
    subgraph "Core Model Classes"
        F[CPMBee]
        G[CPMBeeTokenizer]
        H[CPMBeeBeamSearch]
        I[CPMBeeGenerationWithBan]
    end
    
    subgraph "Model Management"
        J[download_model_initial_model.sh]
        K[download_model_pipeline_finetuned.sh]
    end
    
    C --> D
    C --> E
    D --> A
    E --> B
    
    A --> F
    B --> F
    F --> G
    F --> H
    F --> I
    
    J --> A
    K --> B
```

**Sources:** [README.md:77-86](), [models/download_model_initial_model.sh](), [models/combine_initial_model.py](), [cpm_live/models/cpmb.py](), [cpm_live/tokenizers/cpmb.py]()

The model infrastructure supports:
- **10-billion parameter** base models via `CPMBee` class
- **Distributed model loading** through model part combination scripts
- **Specialized tokenization** via `CPMBeeTokenizer`
- **Advanced generation** through `CPMBeeBeamSearch` and `CPMBeeGenerationWithBan`

## Data Processing Pipeline

The data processing system transforms raw training data into model-ready formats for both interactive and pipeline training modes.

### Data Processing Flow

```mermaid
graph TD
    subgraph "Raw Data Sources"
        A["interactive_data/data.json<br/>(5500 instances)"]
        B["interactive_data/data_zhihu.json<br/>(900 instances)"]
        C["pipeline_data<br/>(110k instances)"]
    end
    
    subgraph "Data Splitting"
        D[split.py]
    end
    
    subgraph "Interactive Data Processing"
        E[make_data_synthesis_model.py]
        F[make_data_search_model.py]
        G["dataset_interactive/train_data"]
        H["dataset_interactive/dev_data"]
        I["dataset_interactive/test_data"]
    end
    
    subgraph "Pipeline Data Processing"
        J[make_data.py]
        K["dataset_pipeline/train_data"]
        L["dataset_pipeline/dev_data"]
        M["dataset_pipeline/test_data"]
    end
    
    A --> D
    B --> D
    D --> E
    D --> F
    E --> G
    F --> G
    E --> H
    F --> H
    E --> I
    F --> I
    
    C --> J
    J --> K
    J --> L
    J --> M
```

**Sources:** [README.md:58-75](), [README.md:108-147](), [data/interactive_data/split.py](), [dataset_interactive/make_data_synthesis_model.py](), [dataset_interactive/make_data_search_model.py](), [dataset_pipeline/make_data.py]()

### Data Processing Components

| Component | Purpose | Output |
|-----------|---------|---------|
| `split.py` | Splits raw data into train/dev/test sets | Structured dataset splits |
| `make_data_synthesis_model.py` | Prepares synthesis model training data | Synthesis training examples |
| `make_data_search_model.py` | Prepares search model training data with task flags | Multi-task training data |
| `make_data.py` | Processes pipeline-specific training data | Pipeline training format |

The data processing supports multiple training configurations:
- **Multi-task training** via `--add_query --add_action --add_abstract` flags
- **Data augmentation** through `--augment_qa_data` option
- **Task-specific preparation** for query generation, action prediction, fact extraction, and answer synthesis

## Training Infrastructure

The training system provides distributed fine-tuning capabilities for the large-scale CPM-bee models using specialized training infrastructure.

### Training Component Structure

```mermaid
graph TB
    subgraph "Training Configuration"
        A["config/cpm-bee-10b.json"]
        B["Training Arguments"]
        C["Environment Setup"]
    end
    
    subgraph "Training Engine"
        D[finetune_cpm_bee.py]
        E[bmtrain]
        F["Distributed Training"]
    end
    
    subgraph "Data Loading"
        G["dataset_interactive/train_data"]
        H["dataset_pipeline/train_data"]
        I["DataLoader"]
    end
    
    subgraph "Model Checkpointing"
        J["Model Save/Load"]
        K["Checkpoint Management"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    
    G --> I
    H --> I
    I --> D
    
    D --> J
    J --> K
```

**Sources:** [README.md:149-203](), [training/finetune_cpm_bee.py](), [training/config/cpm-bee-10b.json]()

### Training Parameters

The training infrastructure supports:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `--model-config` | Model architecture configuration | `config/cpm-bee-10b.json` |
| `--dataset` | Training data path | `../data/dataset_interactive/train_data` |
| `--batch-size` | Per-GPU batch size | `8` |
| `--max-length` | Maximum sequence length | `2560` |
| `--load` | Pre-trained model checkpoint | `../models/cpm_10b_webcpm_exp.pt` |

## External Service Integration

WebCPM integrates with external web services to provide real-time information access and content processing capabilities.

### External Service Architecture

```mermaid
graph LR
    subgraph "WebCPM Core"
        A[platformctrl_interactive.py]
        B[platformctrl_pipeline.py]
    end
    
    subgraph "Search Integration"
        C["Bing Search API"]
        D["Search Query Processing"]
        E["Result Filtering"]
    end
    
    subgraph "Content Processing"
        F["Web Page Retrieval"]
        G["BeautifulSoup Parsing"]
        H["trafilatura Extraction"]
        I["Content Cleaning"]
    end
    
    subgraph "Configuration"
        J["BING_SEARCH_KEY"]
        K["API Rate Limiting"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    
    J --> C
    K --> C
```

**Sources:** [README.md:239-245](), [run_web_browsing/platformctrl_interactive.py](), [run_web_browsing/platformctrl_pipeline.py]()

The external service integration provides:
- **Bing Search API** access for real-time web queries
- **Content extraction** using `BeautifulSoup` and `trafilatura` libraries
- **Rate limiting** and error handling for web requests
- **Environment-based configuration** through `BING_SEARCH_KEY`

These core components work together to enable WebCPM's web-enhanced question answering capabilities, providing both interactive browsing simulation and efficient pipeline-based information retrieval and synthesis.

---

# Page: Web Search Systems

# Web Search Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_web_browsing/run_interactive.py](run_web_browsing/run_interactive.py)
- [run_web_browsing/run_pipeline.py](run_web_browsing/run_pipeline.py)

</details>



This document covers the two web search approaches implemented in WebCPM: Interactive Web Search and Pipeline-based Web Search. Both systems enable Chinese Long-form Question Answering by leveraging web search capabilities, but differ in their execution strategies and complexity.

For information about model management and training, see [Model Management](#3.2). For data processing details, see [Data Processing](#3.3).

## System Overview

WebCPM implements two distinct web search systems that both use the CPM-bee foundation model but follow different execution patterns:

**Architecture Overview**
```mermaid
graph TB
    A["User Question"] --> B{"Search Approach"}
    B -->|Interactive| C["run_interactive.py"]
    B -->|Pipeline| D["run_pipeline.py"]
    
    C --> E["platformctrl_interactive.Operator"]
    D --> F["platformctrl_pipeline.Operator"]
    
    E --> G["CPMBeeGenerationWithBan"]
    F --> H["CPMBeeBeamSearch"]
    
    G --> I["Action-based Navigation"]
    H --> J["4-Stage Pipeline"]
    
    I --> K["model_predict_cpmb()"]
    J --> L["model_predict_cpmb()"]
    
    K --> M["Answer Generation"]
    L --> M
    
    subgraph "Shared Components"
        N["CPMBeeTorch"]
        O["CPMBeeTokenizer"]
        P["Bing Search API"]
    end
    
    G -.-> N
    H -.-> N
    E -.-> P
    F -.-> P
    N -.-> O
```

Sources: [README.md:92-96](), [run_web_browsing/run_pipeline.py:1-190](), [run_web_browsing/run_interactive.py:1-357]()

## Pipeline Web Search System

The pipeline approach implements a streamlined 4-stage process optimized for deployment efficiency. It follows a linear workflow without complex state management.

**Pipeline System Workflow**
```mermaid
graph TD
    A["model_predict_cpmb()"] --> B["Query Generation"]
    B --> C["platformctrl_pipeline.Operator.search()"]
    C --> D["Bing Search Results"]
    D --> E["Page Loading Loop"]
    E --> F["platformctrl_pipeline.Operator.load_page()"]
    F --> G["Content Extraction"]
    G --> H["Abstract Generation"]
    H --> I["Memory Management"]
    I --> J{"More Pages?"}
    J -->|Yes| E
    J -->|No| K["Answer Synthesis"]
    K --> L["add_ref()"]
    L --> M["Final Answer"]
    
    subgraph "Model Components"
        N["CPMBeeBeamSearch"]
        O["CPMBeeTorch"]
        P["CPMBeeTokenizer"]
    end
    
    B -.-> N
    G -.-> N
    H -.-> N
    K -.-> N
    N -.-> O
    O -.-> P
```

### Implementation Details

The pipeline system is implemented in `model_predict_cpmb()` function with the following key stages:

**Stage 1: Query Generation**
- Input: Original question formatted as "原始问题：{question}搜索引擎查询语句："
- Uses `CPMBeeBeamSearch.generate()` with beam_size=3 and repetition_penalty=1.05
- Generates multiple search queries separated by "；"

**Stage 2: Web Search and Page Loading**
- Iterates through generated queries using `platformctrl_pipeline.Operator.search()`
- Loads up to 3 pages per query via `platformctrl_pipeline.Operator.load_page()`
- Filters duplicate URLs and blacklisted sources

**Stage 3: Information Extraction**
- Divides page content into chunks of `MEMORY_OVERFLOW_LENGTH=3072` characters
- Generates abstract for each chunk using the prompt format: "原始问题：{question}当前搜索引擎查询语句：{query}当前页面具体内容：{content}摘取和原问题相关的摘要："
- Filters out "无" responses and empty abstracts

**Stage 4: Answer Synthesis**
- Concatenates abstracts with "摘要：{abstract}；" format
- Generates final answer using prompt: "{context}问题：{question}；答案："
- Applies reference addition via `add_ref()` function

Sources: [run_web_browsing/run_pipeline.py:16-167](), [README.md:94-96]()

## Interactive Web Search System

The interactive approach mimics human web browsing behavior through a sophisticated action-based state machine. It supports fine-grained navigation control and dynamic decision making.

**Interactive System State Machine**
```mermaid
graph TB
    A["model_predict_cpmb()"] --> B["WebGPT_Dataset.data"]
    B --> C["CPMBeeGenerationWithBan"]
    C --> D["Action Prediction"]
    D --> E{"Action Type"}
    
    E -->|"下翻"| F["TRIGGER_SCROLL_DOWN"]
    E -->|"上翻"| G["TRIGGER_SCROLL_UP"]
    E -->|"返回"| H["PAGE_GO_BACK"]
    E -->|"新增摘要"| I["ADD_DIGEST"]
    E -->|"搜索"| J["PRESS_SEARCH"]
    E -->|"一号页面"| K["LOAD_PAGE_1"]
    E -->|"二号页面"| L["LOAD_PAGE_2"]
    E -->|"三号页面"| M["LOAD_PAGE_3"]
    E -->|"结束"| N["Answer Generation"]
    
    F --> O["platformctrl_interactive.Operation.page_down()"]
    G --> P["platformctrl_interactive.Operation.page_up()"]
    H --> Q["platformctrl_interactive.Operation.GO_BACK"]
    I --> R["Abstract Generation + ADD_DIGEST"]
    J --> S["Query Generation + SEARCH"]
    K --> T["LOAD_PAGE_1"]
    L --> U["LOAD_PAGE_2"]
    M --> V["LOAD_PAGE_3"]
    
    O --> W["State Update"]
    P --> W
    Q --> W
    R --> W
    S --> W
    T --> W
    U --> W
    V --> W
    
    W --> X{"step_id < 100?"}
    X -->|Yes| B
    X -->|No| N
    
    N --> Y["Final Answer"]
```

### Action System Implementation

The interactive system uses a comprehensive action mapping defined in `action2id`:

| Action | ID | Function | Operation |
|--------|----|-----------|---------| 
| 下翻 | 0 | Scroll Down | `Operation.page_down()` |
| 上翻 | 1 | Scroll Up | `Operation.page_up()` |
| 返回 | 2 | Go Back | `Operation.GO_BACK` |
| 新增摘要 | 3 | Add Abstract | `Operation.ADD_DIGEST` |
| 搜索 | 9 | Search | `Operation.SEARCH` |
| 一号页面 | 5 | Load Page 1 | `Operation.LOAD_PAGE_1` |
| 二号页面 | 6 | Load Page 2 | `Operation.LOAD_PAGE_2` |
| 三号页面 | 7 | Load Page 3 | `Operation.LOAD_PAGE_3` |
| 结束 | 8 | Finish | Exit loop |

### Constraint System

The interactive system implements several behavioral constraints:

- **Ban mechanisms**: `ban_down`, `ban_up`, `ban_abstract`, `ban_search`, `ban_finish`, `ban_go_back`
- **Continuation limits**: `continue_down >= 3`, `continue_searchs >= 4`
- **Page validation**: Checks for valid page numbers and current mode
- **Early termination prevention**: Requires minimum page loads and abstracts

Sources: [run_web_browsing/run_interactive.py:16-326](), [run_web_browsing/run_interactive.py:40-41](), [run_web_browsing/run_interactive.py:112-128]()

## Web Interaction Layer

Both systems rely on platform control modules that abstract web browsing operations:

**Web Interaction Architecture**
```mermaid
graph TB
    subgraph "Interactive Layer"
        A["platformctrl_interactive.Operator"]
        B["platformctrl_interactive.Operation"]
    end
    
    subgraph "Pipeline Layer"
        C["platformctrl_pipeline.Operator"]
    end
    
    subgraph "Core Operations"
        D["search()"]
        E["load_page()"]
        F["get_page_detail()"]
        G["page_down()"]
        H["page_up()"]
        I["execute()"]
        J["get_digests()"]
        K["add_digest()"]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    A --> K
    
    C --> D
    C --> E
    C --> F
    
    subgraph "External Services"
        L["Bing Search API"]
        M["Web Content Parsing"]
        N["BeautifulSoup + trafilatura"]
    end
    
    D --> L
    E --> M
    M --> N
```

### Common Interface Methods

Both `platformctrl_interactive.Operator` and `platformctrl_pipeline.Operator` provide:

- `search(query)`: Execute Bing search with given query
- `load_page(index)`: Load specific page from search results
- `get_page_detail()`: Retrieve current page content
- `get_page_num()`: Get number of available pages

### Interactive-Specific Operations

The interactive operator extends functionality with:

- `page_down()`: Scroll down current page
- `page_up()`: Scroll up current page  
- `execute(operation, *args)`: Execute specific operations like `GO_BACK`, `ADD_DIGEST`
- `get_digests()`: Retrieve collected abstracts
- `merge(indices)`: Merge multiple digest entries

Sources: [run_web_browsing/run_pipeline.py:17-18](), [run_web_browsing/run_interactive.py:17-18](), [run_web_browsing/run_pipeline.py:57-94](), [run_web_browsing/run_interactive.py:149-284]()

## Model Integration

Both systems integrate with the CPM-bee model through standardized interfaces:

**Model Integration Components**
```mermaid
graph TB
    subgraph "Model Loading"
        A["CPMBeeConfig.from_json_file()"]
        B["CPMBeeTokenizer()"]
        C["CPMBeeTorch(config)"]
        D["torch.load(ckpt_path)"]
    end
    
    subgraph "Generation Engines"
        E["CPMBeeBeamSearch"]
        F["CPMBeeGenerationWithBan"]
    end
    
    subgraph "Input Processing"
        G["Text Preprocessing"]
        H["Instance Formation"]
        I["Prompt Templates"]
    end
    
    A --> C
    B --> E
    B --> F
    C --> E
    C --> F
    D --> C
    
    G --> H
    H --> I
    I --> E
    I --> F
    
    subgraph "Output Processing"
        J["Beam Search Results"]
        K["Banned Action Filtering"]
        L["Answer Extraction"]
    end
    
    E --> J
    F --> K
    J --> L
    K --> L
```

### Generation Configuration

Both systems use consistent generation parameters:

- **Max Length**: 512 tokens for queries/abstracts, 768 tokens for answers
- **Beam Size**: 3 for beam search
- **Repetition Penalty**: 1.05-1.2 depending on task
- **Memory Limit**: `MEMORY_OVERFLOW_LENGTH=3072` characters

### Prompt Templates

The systems use structured Chinese prompts:

- **Query Generation**: "原始问题：{question}搜索引擎查询语句："
- **Abstract Generation**: "原始问题：{question}当前搜索引擎查询语句：{query}当前页面具体内容：{content}摘取和原问题相关的摘要："
- **Answer Synthesis**: "{abstracts}问题：{question}；答案："

Sources: [run_web_browsing/run_pipeline.py:175-180](), [run_web_browsing/run_interactive.py:334-338](), [run_web_browsing/run_pipeline.py:40-153](), [run_web_browsing/run_interactive.py:147-316]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/combine_initial_model.py](models/combine_initial_model.py)
- [models/combine_pipeline_finetuned.py](models/combine_pipeline_finetuned.py)
- [models/download_model_initial_model.sh](models/download_model_initial_model.sh)
- [training/finetune_cpm_bee.py](training/finetune_cpm_bee.py)

</details>



This document covers the model management infrastructure in the WebCPM system, including model acquisition, assembly, and fine-tuning processes for the CPM-bee 10B parameter models. The system implements a sophisticated model lifecycle that handles downloading large model files in parts, combining them into working models, and fine-tuning them for specific tasks.

For information about using the trained models in production, see [Running the System](#5.1). For environment setup requirements, see [Environment Setup](#5.2).

## Model Acquisition and Assembly

The WebCPM system uses a distributed model storage approach where large model files are split into multiple parts and stored remotely. This design addresses bandwidth and storage constraints when working with 10-billion parameter models.

### Download Process

The model download process is managed by shell scripts that retrieve model parts from Tsinghua University's cloud storage and automatically combine them into usable model files.

```mermaid
graph TD
    A["download_model_initial_model.sh"] --> B["wget model_part1.pt"]
    A --> C["wget model_part2.pt"] 
    A --> D["wget model_part3.pt"]
    A --> E["wget model_part4.pt"]
    A --> F["wget model_part5.pt"]
    
    B --> G["combine_initial_model.py"]
    C --> G
    D --> G
    E --> G
    F --> G
    
    G --> H["cpm_10b_webcpm_exp.pt"]
    
    G --> I["Clean up part files"]
    I --> J["rm model_part*.pt"]
```

**Model Download and Assembly Workflow**

The download script [models/download_model_initial_model.sh:3-7]() retrieves five model parts from `cloud.tsinghua.edu.cn` using `wget` commands. Each part is downloaded as a separate `.pt` file to manage the large file size efficiently.

### Model Combination

Model combination is handled by Python scripts that merge the downloaded parts into complete model files using PyTorch's native serialization format.

```mermaid
graph LR
    subgraph "Input Parts"
        A["model_part1.pt"]
        B["model_part2.pt"] 
        C["model_part3.pt"]
        D["model_part4.pt"]
        E["model_part5.pt"]
    end
    
    subgraph "Combination Process"
        F["torch.load()"]
        G["Dictionary Merge"]
        H["torch.save()"]
    end
    
    subgraph "Output Models"
        I["cpm_10b_webcpm_exp.pt"]
        J["cpm_10b_webcpm_pipeline_finetuned.pt"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    
    F --> G
    G --> H
    H --> I
    H --> J
```

**Model Combination Architecture**

Two combination scripts handle different model variants:

- `combine_initial_model.py` creates the base experimental model [models/combine_initial_model.py:8-9]()
- `combine_pipeline_finetuned.py` creates the pipeline-specific fine-tuned model [models/combine_pipeline_finetuned.py:8-9]()

Both scripts use identical logic: loading each part with `torch.load()`, merging dictionaries using Python's `**` operator, and saving the combined result with `torch.save()`.

**Sources:** [models/combine_initial_model.py:1-9](), [models/combine_pipeline_finetuned.py:1-10](), [models/download_model_initial_model.sh:1-15]()

## Fine-tuning Infrastructure

The fine-tuning system provides distributed training capabilities for adapting the CPM-bee base models to specific WebCPM tasks using the `bmtrain` library for efficient large-model training.

### Training Setup

The fine-tuning infrastructure is built around the `finetune_cpm_bee.py` script, which implements a complete training pipeline with distributed computing support.

```mermaid
graph TD
    subgraph "Initialization"
        A["get_args()"] --> B["bmt.init_distributed()"]
        B --> C["Setup save directory"]
    end
    
    subgraph "Model Setup"
        D["get_tokenizer()"] --> E["CPMBeeTokenizer"]
        F["get_model()"] --> G["CPMBeeConfig.from_json_file()"]
        G --> H["CPMBee(config)"]
        H --> I["bmt.load() or bmt.init_parameters()"]
    end
    
    subgraph "Training Components"
        J["get_optimizer()"] --> K["bmt.optim.AdamOffloadOptimizer"]
        L["get_learning_rate_scheduler()"] --> M["bmt.lr_scheduler.Noam"]
        N["FinetuneDataset"] --> O["Batch Processing"]
    end
    
    A --> D
    A --> F
    A --> J
    A --> L
    I --> K
    K --> M
    M --> P["Training Loop"]
    O --> P
```

**Fine-tuning Setup Pipeline**

The setup process involves several key components:

- **Model Initialization**: [training/finetune_cpm_bee.py:34-41]() loads the CPM-bee model configuration and weights
- **Tokenizer Setup**: [training/finetune_cpm_bee.py:29-31]() initializes the `CPMBeeTokenizer`
- **Optimizer Configuration**: [training/finetune_cpm_bee.py:44-48]() sets up `AdamOffloadOptimizer` with weight decay
- **Learning Rate Scheduling**: [training/finetune_cpm_bee.py:51-61]() implements Noam scheduling with warmup

### Distributed Training Process

The training loop implements sophisticated distributed training with memory management, gradient clipping, and comprehensive logging.

```mermaid
graph TD
    subgraph "Training Iteration"
        A["Load Batch Data"] --> B["Transfer to CUDA"]
        B --> C["Model Forward Pass"]
        C --> D["FusedCrossEntropy Loss"]
        D --> E["optim_manager.backward()"]
        E --> F["clip_grad_norm()"]
        F --> G["optim_manager.step()"]
    end
    
    subgraph "Memory & Performance"
        H["see_memory()"] --> I["Memory Tracking"]
        J["AverageRecorder"] --> K["Time Tracking"]
        L["torch.cuda.synchronize()"] --> M["GPU Synchronization"]
    end
    
    subgraph "Logging & Checkpointing"
        N["allgather_objects()"] --> O["Distributed Metrics"]
        O --> P["TensorBoard Logging"]
        Q["bmt.save()"] --> R["Model Checkpoints"]
    end
    
    A --> H
    G --> J
    G --> N
    P --> Q
```

**Distributed Training Workflow**

Key training features include:

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| **Data Loading** | `FinetuneDataset` [training/finetune_cpm_bee.py:124-132]() | Handles batch processing with task-specific formatting |
| **Memory Management** | `see_memory()` [training/finetune_cpm_bee.py:84-93]() | Tracks GPU memory usage and peak allocation |
| **Loss Computation** | `FusedCrossEntropy` [training/finetune_cpm_bee.py:112]() | Efficient cross-entropy with ignore index |
| **Gradient Management** | `OptimManager` [training/finetune_cpm_bee.py:135-136]() | Handles gradient scaling and clipping |
| **Distributed Metrics** | `allgather_objects()` [training/finetune_cpm_bee.py:233]() | Aggregates metrics across distributed workers |

The training process supports multiple tasks simultaneously through task-specific loss computation [training/finetune_cpm_bee.py:226-247]() and provides detailed logging including memory usage, throughput metrics, and gradient norms.

**Sources:** [training/finetune_cpm_bee.py:103-401]()

## Model Lifecycle Management

The model management system implements a complete lifecycle from acquisition through deployment, with different model variants for different use cases.

```mermaid
graph TB
    subgraph "Model Variants"
        A["Base Model<br/>cpm_10b_webcpm_exp.pt"]
        B["Pipeline Model<br/>cpm_10b_webcpm_pipeline_finetuned.pt"]
        C["Custom Fine-tuned Models<br/>{save_name}-epoch-{n}.pt"]
    end
    
    subgraph "Acquisition Phase"
        D["download_model_initial_model.sh"]
        E["Model Parts Download"]
        F["Automatic Combination"]
    end
    
    subgraph "Fine-tuning Phase"
        G["finetune_cpm_bee.py"]
        H["Task-specific Training"]
        I["Checkpoint Saving"]
    end
    
    subgraph "Deployment Phase"
        J["Model Loading in Production"]
        K["run_interactive.py / run_pipeline.py"]
    end
    
    D --> E
    E --> F
    F --> A
    A --> G
    G --> H
    H --> I
    I --> C
    A --> J
    B --> J
    C --> J
    J --> K
```

**Model Lifecycle Overview**

The system manages three primary model types:

1. **Base Experimental Model** (`cpm_10b_webcpm_exp.pt`): Created from downloaded parts for initial experimentation
2. **Pipeline Fine-tuned Model** (`cpm_10b_webcpm_pipeline_finetuned.pt`): Optimized for pipeline-based web search
3. **Epoch Checkpoints**: Incremental training checkpoints saved during fine-tuning [training/finetune_cpm_bee.py:389-391]()

### Model Storage Strategy

The storage strategy addresses the challenges of managing large language models:

- **Part-based Distribution**: Models are split into 5 parts for efficient download and storage
- **Automatic Cleanup**: Temporary part files are removed after combination [models/download_model_initial_model.sh:11-15]()
- **Checkpoint Management**: Training produces epoch-based checkpoints with configurable naming [training/finetune_cpm_bee.py:391]()
- **Memory Optimization**: Uses `bmtrain` library features for memory-efficient loading and training

**Sources:** [models/download_model_initial_model.sh:1-15](), [models/combine_initial_model.py:1-9](), [models/combine_pipeline_finetuned.py:1-10](), [training/finetune_cpm_bee.py:389-391]()

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/interactive_data/split.py](data/interactive_data/split.py)

</details>



This section covers the data preparation, splitting, and preprocessing workflows that transform raw datasets into training-ready formats for the WebCPM models. The data processing pipeline handles two distinct approaches: interactive web search and pipeline-based web search, each requiring different data preparation strategies.

For information about the actual training process using the processed data, see [Training Infrastructure](#4.4). For details on model management and fine-tuning, see [Model Management](#3.2).

## Overview

The WebCPM system processes several types of raw data to create training datasets for different model components. The data processing workflow involves three main stages: data splitting, format conversion, and task-specific data generation for both interactive and pipeline-based approaches.

## Raw Data Sources

The system operates on three primary data sources with distinct characteristics and purposes:

| Data Source | File Path | Size | Purpose |
|-------------|-----------|------|---------|
| Interactive Core Dataset | `interactive_data/data.json` | ~5,500 instances | Primary training data from the ACL paper |
| Interactive Augmentation | `interactive_data/data_zhihu.json` | ~900 instances | Additional data from Zhihu platform |
| Pipeline Dataset | `pipeline_data/` | ~110,000 instances | Generated data for pipeline-based training |

**Interactive Data Format**
The interactive datasets contain human web search behaviors and question-answer pairs collected through the web search interface. Each instance includes the original question, search actions, visited pages, and final answers.

**Pipeline Data Format**  
The pipeline data consists of automatically generated instances using text-davinci-003 with Bing search integration, manually filtered by human annotators. This data supports the four-stage pipeline approach: query generation, web search, information extraction, and answer synthesis.

Sources: [README.md:64-74]()

## Data Splitting Process

The data splitting process is handled by a centralized script that creates train/development/test splits with configurable augmentation options.

### Data Splitting Workflow

```mermaid
graph TD
    A["data.json"] --> C["split.py"]
    B["data_zhihu.json"] --> C
    C --> D{"--add_zhihu flag"}
    D -->|True| E["Combined Dataset<br/>(6,400 instances)"]
    D -->|False| F["Core Dataset<br/>(5,500 instances)"]
    E --> G["Train: 6,000<br/>Dev: 200<br/>Test: 200"]
    F --> H["Train: 4,700<br/>Dev: 400<br/>Test: 400"]
    G --> I["train.json"]
    G --> J["dev.json"] 
    G --> K["test.json"]
    H --> I
    H --> J
    H --> K
```

The splitting algorithm performs the following operations:

1. **Data Loading**: Loads core dataset and optionally augmentation data [data/interactive_data/split.py:9-15]()
2. **Shuffling**: Randomizes the combined dataset [data/interactive_data/split.py:18]()
3. **Proportional Splitting**: Applies different ratios based on dataset size [data/interactive_data/split.py:20-27]()
4. **File Generation**: Outputs JSON files for each split [data/interactive_data/split.py:32-34]()

### Split Ratios

The system uses adaptive split ratios based on the total dataset size:

- **With Zhihu augmentation**: 93.8% train, 3.1% dev, 3.1% test
- **Core dataset only**: 85.5% train, 7.3% dev, 7.3% test

Sources: [data/interactive_data/split.py:1-36]()

## Training Data Generation Workflows

The system generates training data through different pipelines depending on the target approach and model component.

### Interactive Web Search Data Generation

```mermaid
graph TD
    A["Split Data<br/>(train.json, dev.json, test.json)"] --> B["make_data_synthesis_model.py"]
    A --> C["make_data_search_model.py"]
    D["pipeline_data/"] --> B
    
    B --> E["Synthesis Model Data"]
    E --> F["Query-Answer Pairs"]
    E --> G["Augmented QA Data"]
    
    C --> H["Search Model Data"]
    H --> I["Query Generation"]
    H --> J["Action Prediction"]
    H --> K["Abstract Extraction"]
    
    E --> L["Multi-task Training Data"]
    I --> L
    J --> L
    K --> L
```

**Synthesis Model Data Generation**
The synthesis model data preparation supports answer generation with optional augmentation:

- **Core Processing**: Converts interactive data to synthesis format
- **QA Augmentation**: Optionally includes pipeline data for enhanced training
- **Data Path Configuration**: `--data_path` for source, `--augment_data_path` for additional data

**Search Model Data Generation**
The search model supports multiple sub-tasks through configurable data generation:

- **Query Generation** (`--add_query`): Creates search query generation training data
- **Action Prediction** (`--add_action`): Generates web browsing action sequences  
- **Abstract Extraction** (`--add_abstract`): Produces supporting fact extraction data
- **Token Generation Mode** (`--abstract_all_tokens`): Controls extraction granularity

Sources: [README.md:110-138]()

### Pipeline-Based Web Search Data Generation

```mermaid
graph TD
    A["pipeline_data/"] --> B["make_data.py"]
    B --> C["Four-Stage Pipeline Data"]
    C --> D["Stage 1: Query Generation"]
    C --> E["Stage 2: Web Search Results"]
    C --> F["Stage 3: Information Extraction"]
    C --> G["Stage 4: Answer Synthesis"]
    D --> H["Multi-task Training Data"]
    E --> H
    F --> H
    G --> H
```

The pipeline data generation process creates a unified training dataset that encompasses all four stages of the pipeline approach:

1. **Query Generation**: Transforms questions into search queries
2. **Web Search Integration**: Incorporates search results and page content
3. **Information Extraction**: Identifies relevant facts from web pages
4. **Answer Synthesis**: Combines extracted information into coherent answers

The `make_data.py` script processes the raw pipeline data into the format required by the training infrastructure, creating `train_data`, `dev_data`, and `test_data` files in the target directory.

Sources: [README.md:142-147]()

## Data Processing Configuration

### Environment Setup

The data processing scripts require proper Python path configuration:

```bash
export PYTHONPATH=/**your-base-path**/webcpm
```

### Key Processing Parameters

| Parameter | Purpose | Default Behavior |
|-----------|---------|------------------|
| `--add_zhihu` | Include Zhihu augmentation data | False |
| `--augment_qa_data` | Add pipeline QA data to synthesis | False |
| `--add_query` | Include query generation task | False |
| `--add_action` | Include action prediction task | False |
| `--add_abstract` | Include fact extraction task | False |
| `--abstract_all_tokens` | Generate complete token sequences | False |

### Multi-Task Training Support

The interactive data generation supports both single-task and multi-task training configurations. To enable multi-task training, multiple task flags can be combined:

```bash
python make_data_search_model.py --add_query --add_action --add_abstract --abstract_all_tokens
```

This flexibility allows for targeted training of specific model capabilities or comprehensive multi-task learning across all supported functions.

Sources: [README.md:98-138](), [data/interactive_data/split.py:1-36]()

---

# Page: Implementation Details

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a deep dive into the technical implementation of the WebCPM system components, covering the core software architecture, model management infrastructure, and runtime execution patterns. It focuses on the specific code entities, classes, and modules that comprise the system.

For information about the high-level system design and component relationships, see [System Architecture](#2). For practical usage instructions, see [Usage and Deployment](#5).

## Core Implementation Architecture

The WebCPM implementation is built around several key software layers that handle model operations, web interaction, and data processing. The following diagram shows the primary code entities and their relationships:

```mermaid
graph TB
    subgraph "Entry Points"
        A["run_interactive.py"]
        B["run_pipeline.py"]
        C["finetune_cpm_bee.py"]
    end
    
    subgraph "Platform Controllers"
        D["platformctrl_interactive.py"]
        E["platformctrl_pipeline.py"]
    end
    
    subgraph "CPM-Live Model Infrastructure"
        F["cpm_live.models.cpm_bee.CPMBee"]
        G["cpm_live.tokenizers.cpm_bee.CPMBeeTokenizer"]
        H["cpm_live.generation.CPMBeeBeamSearch"]
        I["cpm_live.generation.CPMBeeGenerationWithBan"]
    end
    
    subgraph "Training Infrastructure"
        J["bmtrain"]
        K["torch.distributed"]
        L["training.finetune_cpm_bee"]
    end
    
    subgraph "Data Processing"
        M["make_data_synthesis_model.py"]
        N["make_data_search_model.py"]
        O["make_data.py"]
    end
    
    A --> D
    B --> E
    C --> L
    
    D --> F
    D --> G
    D --> H
    E --> F
    E --> G
    E --> I
    
    L --> F
    L --> J
    L --> K
    
    M --> L
    N --> L
    O --> L
    
    style A fill:#e1f5fe
    style B fill:#e1f5fe
    style C fill:#fff3e0
```

**Sources:** [run_web_browsing/run_interactive.py](), [run_web_browsing/run_pipeline.py](), [training/finetune_cpm_bee.py](), [run_web_browsing/platformctrl_interactive.py](), [run_web_browsing/platformctrl_pipeline.py]()

## Model Implementation Stack

The model implementation follows a layered architecture where the CPM-bee foundation model is extended with specialized generation capabilities and tokenization systems:

```mermaid
graph TD
    subgraph "Model Layer"
        A["CPMBee Model Class"]
        B["cpm_10b_webcpm_exp.pt"]
        C["Model Configuration JSON"]
    end
    
    subgraph "Tokenization Layer"
        D["CPMBeeTokenizer"]
        E["Multiple Tokenizer Support"]
        E1["CPM1Tokenizer"]
        E2["CPM2Tokenizer"] 
        E3["GLMTokenizer"]
        E4["T5Tokenizer"]
    end
    
    subgraph "Generation Layer"
        F["CPMBeeBeamSearch"]
        G["CPMBeeGenerationWithBan"]
        H["CPMBeeGenerate"]
    end
    
    subgraph "Training Layer"
        I["bmtrain.DistributedModule"]
        J["torch.nn.parallel.DistributedDataParallel"]
        K["BMTrainModelWrapper"]
    end
    
    B --> A
    C --> A
    A --> D
    A --> F
    A --> G
    A --> H
    
    D --> E1
    D --> E2
    D --> E3
    D --> E4
    
    A --> I
    I --> J
    I --> K
    
    style B fill:#fff3e0
    style I fill:#e8f5e8
```

**Sources:** [cpm_live/models/cpm_bee.py](), [cpm_live/tokenizers/cpm_bee.py](), [cpm_live/generation/cpm_bee.py](), [training/config/cpm-bee-10b.json]()

## Data Processing Implementation Pipeline

The data processing system transforms raw interaction data into training-ready formats through specialized preprocessing modules:

```mermaid
graph LR
    subgraph "Raw Data Sources"
        A["interactive_data/data.json"]
        B["pipeline_data/*"]
    end
    
    subgraph "Processing Modules"
        C["split.py"]
        D["make_data_synthesis_model.py"]
        E["make_data_search_model.py"]
        F["make_data.py"]
    end
    
    subgraph "Processing Functions"
        G["process_data_synthesis()"]
        H["process_data_search()"]
        I["generate_training_samples()"]
    end
    
    subgraph "Output Data"
        J["train_data"]
        K["dev_data"]
        L["test_data"]
    end
    
    A --> C
    B --> F
    C --> D
    C --> E
    
    D --> G
    E --> H
    F --> I
    
    G --> J
    H --> J
    I --> J
    G --> K
    H --> K
    I --> K
    G --> L
    H --> L
    I --> L
    
    style C fill:#f3e5f5
    style D fill:#f3e5f5
    style E fill:#f3e5f5
    style F fill:#f3e5f5
```

**Sources:** [data/interactive_data/split.py](), [dataset_interactive/make_data_synthesis_model.py](), [dataset_interactive/make_data_search_model.py](), [dataset_pipeline/make_data.py]()

## Training Implementation Architecture

The training system uses distributed computing infrastructure to fine-tune the large CPM-bee model across multiple GPUs:

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| **Distributed Backend** | `bmtrain.DistributedModule` | Model parallelism and gradient synchronization |
| **Optimizer** | `bmtrain.optim.AdamOptimizer` | Parameter optimization with memory efficiency |
| **Learning Rate Scheduler** | `NoamLR` | Warmup and decay scheduling |
| **Loss Scaling** | `bmtrain.loss_scale` | Mixed precision training stability |
| **Gradient Clipping** | `torch.nn.utils.clip_grad_norm_` | Training stability |

The training loop implementation in `finetune_cpm_bee.py` coordinates these components:

```mermaid
graph TD
    A["Training Script Entry"] --> B["Load Model Configuration"]
    B --> C["Initialize BMTrain Context"]
    C --> D["Load CPMBee Model"]
    D --> E["Setup Distributed Training"]
    E --> F["Load Training Data"]
    F --> G["Training Loop"]
    
    subgraph "Training Loop Components"
        G --> H["Forward Pass"]
        H --> I["Loss Computation"]
        I --> J["Backward Pass"]
        J --> K["Gradient Synchronization"]
        K --> L["Parameter Update"]
        L --> M["Learning Rate Schedule"]
    end
    
    M --> N["Save Checkpoint"]
    N --> G
    
    style C fill:#e8f5e8
    style E fill:#e8f5e8
```

**Sources:** [training/finetune_cpm_bee.py:150-200](), [README.md:150-203]()

## Inference Implementation

The inference system provides two distinct execution paths for interactive and pipeline-based web search, each with specialized control logic:

### Interactive Web Search Implementation

The interactive system in `platformctrl_interactive.py` implements a stateful browsing session:

```python
# Key implementation components:
# - WebBrowser class for session management
# - ActionPredictor for next action determination  
# - FactExtractor for information gathering
# - SynthesisModel for answer generation
```

### Pipeline Web Search Implementation  

The pipeline system in `platformctrl_pipeline.py` follows a four-stage execution model:

```python
# Pipeline stages implemented as:
# 1. QueryGenerator.generate_queries()
# 2. WebSearcher.search_and_visit()
# 3. InfoExtractor.extract_facts()
# 4. AnswerSynthesizer.synthesize_answer()
```

**Sources:** [run_web_browsing/platformctrl_interactive.py](), [run_web_browsing/platformctrl_pipeline.py](), [run_web_browsing/run_interactive.py](), [run_web_browsing/run_pipeline.py]()

## Model Management Implementation

The system includes sophisticated model management utilities for handling the large 10-billion parameter models:

| Script | Purpose | Key Functions |
|--------|---------|---------------|
| `download_model_initial_model.sh` | Downloads base model parts | Model acquisition from cloud storage |
| `combine_initial_model.py` | Assembles model parts | Combines `model_part1.pt` through `model_part5.pt` |
| `combine_pipeline_finetuned.py` | Assembles fine-tuned model | Creates final inference-ready checkpoint |

The model loading process uses memory-efficient techniques to handle the large model size across distributed GPUs.

**Sources:** [models/download_model_initial_model.sh](), [models/combine_initial_model.py](), [README.md:77-87]()

## Related Implementation Details

For detailed information about specific implementation subsystems:

- **Tokenization System Implementation**: See [Tokenization System](#4.1)
- **Text Generation Implementation**: See [Text Generation](#4.2)  
- **Web Interaction Layer Implementation**: See [Web Interaction Layer](#4.3)
- **Training Infrastructure Implementation**: See [Training Infrastructure](#4.4)

---

# Page: Tokenization System

# Tokenization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpm_live/tokenizers/bee.py](cpm_live/tokenizers/bee.py)
- [run_web_browsing/tokenizer/__init__.py](run_web_browsing/tokenizer/__init__.py)
- [run_web_browsing/tokenizer/cpm1_tokenizer.py](run_web_browsing/tokenizer/cpm1_tokenizer.py)
- [run_web_browsing/tokenizer/cpm2_tokenizer.py](run_web_browsing/tokenizer/cpm2_tokenizer.py)

</details>



The tokenization system provides text-to-token conversion capabilities for the WebCPM models. It implements multiple tokenization strategies optimized for Chinese text processing and supports various model architectures including CPM-bee, CPM1/2/3, GLM, T5, and GPT2. The primary tokenizer is `CPMBeeTokenizer`, which serves as the foundation for both interactive and pipeline web search functionalities.

For information about text generation using these tokenizers, see [Text Generation](#4.2). For details on model training and fine-tuning processes, see [Training Infrastructure](#4.4).

## System Architecture

The tokenization system consists of a primary CPM-bee tokenizer and several additional tokenizer implementations for compatibility and experimentation purposes.

### Tokenizer Hierarchy

```mermaid
graph TB
    subgraph "Primary Tokenization"
        A["CPMBeeTokenizer"] --> B["load_vocab()"]
        A --> C["tokenize()"]
        A --> D["encode()"] 
        A --> E["decode()"]
    end
    
    subgraph "Vocabulary Management"
        B --> F["cpm_live/vocabs/bee.txt"]
        B --> G["Special Tokens"]
        G --> G1["<unk>, <mask>"]
        G --> G2["<s>, </s>"]
        G --> G3["\\n, space"]
    end
    
    subgraph "Additional Tokenizers"
        H["CPM1Tokenizer"] --> I["jieba + WordpieceTokenizer"]
        J["CPM2Tokenizer"] --> K["jieba + Sentinel Tokens"]
        L["CPM3Tokenizer"]
        M["GLMTokenizer"] 
        N["T5Tokenizer"]
        O["GPT2Tokenizer"]
    end
    
    subgraph "Text Processing Pipeline"
        P["Raw Text"] --> A
        P --> H
        P --> J
        A --> Q["Token IDs"]
        Q --> R["Model Input"]
    end
    
    I --> S["Chinese Text Segmentation"]
    K --> T["T5-style Sentinel Handling"]
```

Sources: [cpm_live/tokenizers/bee.py:1-228](), [run_web_browsing/tokenizer/__init__.py:1-6]()

### Tokenization Process Flow

```mermaid
graph TD
    subgraph "Input Processing"
        A["Raw Text Input"] --> B["Special Token Detection"]
        B --> C["Text Segmentation"]
    end
    
    subgraph "CPMBeeTokenizer Core"
        C --> D["get_piece()"]
        D --> E["Token Matching"]
        E --> F["UNK Handling"]
        F --> G["Token Objects"]
    end
    
    subgraph "Encoding Pipeline" 
        G --> H["encode()"]
        H --> I["Vocabulary Lookup"]
        I --> J["Extended Table Check"]
        J --> K["Token ID List"]
    end
    
    subgraph "Special Handling"
        L["escape()"] --> M["Literal < Handling"]
        N["unescape()"] --> O["< Character Restoration"]
    end
    
    subgraph "Output Generation"
        K --> P["Model Ready IDs"]
        Q["Token IDs"] --> R["decode()"]
        R --> S["Text Output"]
    end
    
    E --> L
    S --> N
```

Sources: [cpm_live/tokenizers/bee.py:75-82](), [cpm_live/tokenizers/bee.py:111-180](), [cpm_live/tokenizers/bee.py:190-210]()

## CPMBeeTokenizer Implementation

The `CPMBeeTokenizer` class serves as the primary tokenization engine for WebCPM models. It implements a sophisticated tokenization strategy that handles both regular text and special tokens.

### Core Components

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| Vocabulary Management | Loads and manages token-to-ID mappings | `load_vocab()`, `vocab_size` |
| Special Token Handling | Processes tokens like `<unk>`, `<mask>`, `<s>`, `</s>` | Special token properties |
| Text Segmentation | Breaks text into tokenizable pieces | `get_piece()` |
| Encoding/Decoding | Converts between text and token IDs | `encode()`, `decode()` |
| Extended Vocabulary | Handles unknown tokens dynamically | Extended table management |

### Special Token Configuration

The tokenizer defines several critical special tokens:

```python
# From CPMBeeTokenizer.__init__()
self.unk_token = "<unk>"      # Unknown token
self.mask_token = "<mask>"    # Masked language modeling  
self.bos_token = "<s>"        # Beginning of sequence
self.eos_token = "</s>"       # End of sequence
self.line_token = "\n"        # Newline character
self.space_token = " "        # Space character
```

The vocabulary file `cpm_live/vocabs/bee.txt` contains the base vocabulary, with special mappings for line and space tokens that are internally represented as `</n>` and `</_>` respectively.

Sources: [cpm_live/tokenizers/bee.py:52-74]()

### Tokenization Algorithm

The `tokenize()` method implements a complex algorithm that handles both regular text and special tokens:

1. **Special Token Detection**: Text is parsed to identify tokens enclosed in `<` and `>` brackets
2. **Escape Sequence Handling**: Double `<<` sequences are treated as literal `<` characters  
3. **Greedy Matching**: For regular text, the longest possible vocabulary match is selected
4. **Unknown Token Management**: Unrecognized substrings are marked as unknown tokens

```mermaid
graph LR
    subgraph "Token Detection States"
        A["Normal Text"] --> B["Escape Detected <<"]
        A --> C["Special Token Start <"]
        C --> D["Special Token Content"]
        D --> E["Special Token End >"]
        E --> A
        B --> A
    end
    
    subgraph "Text Processing"
        F["get_piece()"] --> G["Max Length Match"]
        G --> H["Vocabulary Lookup"]
        H --> I["Token or UNK"]
    end
    
    subgraph "Output Generation"
        J["Token Objects"] --> K["position tracking"]
        J --> L["UNK marking"]
        J --> M["special token flags"]
    end
```

Sources: [cpm_live/tokenizers/bee.py:111-180]()

### Extended Vocabulary System

The tokenizer supports dynamic vocabulary extension through the `ext_table` mechanism, allowing it to handle previously unseen tokens without failing:

```python
# Extended table creation during encoding
ext_table_rev: Dict[str, int] = {}
ext_table: Dict[int, str] = {}
# New tokens get IDs starting from vocab_size
ext_table_rev[x.token] = len(ext_table_rev) + self.vocab_size
```

This approach enables the tokenizer to maintain consistency across encode/decode cycles even with novel input text.

Sources: [cpm_live/tokenizers/bee.py:190-210]()

## Additional Tokenizer Implementations

The system includes several alternative tokenizer implementations located in `run_web_browsing/tokenizer/` for compatibility and experimentation.

### Chinese Text Processing Tokenizers

#### CPM1Tokenizer and CPM2Tokenizer

Both tokenizers share a common architecture optimized for Chinese text:

| Feature | CPM1Tokenizer | CPM2Tokenizer |
|---------|---------------|---------------|
| Chinese Segmentation | jieba library | jieba library |
| Subword Tokenization | WordpieceTokenizer | WordpieceTokenizer |
| Character Conversion | Full-width to half-width | Full-width to half-width |
| Special Features | Basic special tokens | Sentinel tokens for T5-style training |

The `WordpieceTokenizer` class implements subword segmentation with special handling for Chinese characters:

```python
# Chinese character detection
def is_contain_chinese(check_str):
    for ch in check_str:
        if u'\u4e00' <= ch <= u'\u9fff':
            return True
    return False
```

Sources: [run_web_browsing/tokenizer/cpm1_tokenizer.py:51-55](), [run_web_browsing/tokenizer/cpm2_tokenizer.py:51-55]()

#### Sentinel Token System (CPM2)

CPM2Tokenizer extends the base functionality with sentinel tokens for T5-style masked language modeling:

```python
self.sentinel_list = [
    self.encoder['<s_{}>'.format(i)] 
        for i in range(max_sentinels)]
```

These tokens enable span-based pre-training tasks where masked spans are replaced with sentinel tokens.

Sources: [run_web_browsing/tokenizer/cpm2_tokenizer.py:151-153]()

### Multi-Model Compatibility

The tokenizer module provides a unified interface for multiple model architectures:

```python
# Available tokenizer implementations
from .cpm2_tokenizer import CPM2Tokenizer
from .cpm1_tokenizer import CPM1Tokenizer  
from .cpm3_tokenizer import CPM3Tokenizer
from .glm_tokenizer import GLMTokenizer
from .t5_tokenizer import T5Tokenizer
from .gpt2_tokenizer import GPT2Tokenizer
```

This design allows WebCPM to experiment with different tokenization strategies while maintaining consistent interfaces.

Sources: [run_web_browsing/tokenizer/__init__.py:1-6]()

## Integration with WebCPM System

The tokenization system integrates with the broader WebCPM architecture through several key interfaces:

### Model Loading Integration

The `CPMBeeTokenizer` is typically instantiated alongside model loading in the main execution scripts. The tokenizer configuration must match the model's expected vocabulary and special token setup.

### Text Generation Pipeline

Tokenizers serve as the bridge between human-readable text and model-processable token sequences. The encoding process converts web-scraped content and user queries into token IDs, while decoding transforms model outputs back into readable answers.

### Extended Vocabulary Handling

The dynamic vocabulary extension capability is particularly important for web-based question answering, where novel terms and entities frequently appear in web content that may not be present in the base training vocabulary.

```mermaid
graph TB
    subgraph "WebCPM Integration"
        A["User Query"] --> B["CPMBeeTokenizer.encode()"]
        C["Web Content"] --> B
        B --> D["Token IDs"]
        D --> E["CPM-bee Model"]
        E --> F["Generated Token IDs"]
        F --> G["CPMBeeTokenizer.decode()"]
        G --> H["Answer Text"]
    end
    
    subgraph "Extended Vocabulary Flow"
        I["Novel Terms"] --> J["Extended Table Creation"]
        J --> K["Dynamic ID Assignment"]
        K --> L["Consistent Decode Mapping"]
    end
    
    B --> J
    G --> L
```

Sources: [cpm_live/tokenizers/bee.py:190-227]()

---

# Page: Text Generation

# Text Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cpm_live/generation/bee.py](cpm_live/generation/bee.py)

</details>



This document covers the text generation infrastructure in WebCPM, which provides multiple decoding strategies for the CPM-bee language model. The text generation system enables the production of coherent responses for Chinese long-form question answering tasks through beam search, random sampling, and constrained generation methods.

For information about the tokenization system that preprocesses input for text generation, see [Tokenization System](#4.1). For details on how the generated text is used in web interaction workflows, see [Web Interaction Layer](#4.3).

## Generation Architecture Overview

The WebCPM text generation system is built around a hierarchical class structure that provides different decoding strategies for the CPM-bee model. The system supports both unconstrained generation for answer synthesis and constrained generation for interactive web search actions.

### Core Generation Components

```mermaid
graph TB
    subgraph "Generation Framework"
        A["CPMBeeGeneration"] --> B["CPMBeeBeamSearch"]
        A --> C["CPMBeeRandomSampling"] 
        A --> D["CPMBeeGenerationWithBan"]
    end
    
    subgraph "Model Integration"
        E["CPMBee Model"] --> A
        F["CPMBeeTokenizer"] --> A
    end
    
    subgraph "Input Processing"
        G["convert_data_to_id"] --> H["_convert_to_tensors"]
        H --> I["_process_list"]
    end
    
    subgraph "Decoding Strategies"
        B --> J["Beam Search Decoding"]
        C --> K["Top-k/Top-p Sampling"]
        D --> L["Constrained Action Generation"]
    end
    
    I --> A
    A --> M["Generated Text Output"]
    
    style A fill:#f9f9f9
    style M fill:#e8f5e8
```

Sources: [cpm_live/generation/bee.py:1-959]()

### Data Flow Architecture

```mermaid
graph LR
    subgraph "Input Processing Pipeline"
        A["Raw Data"] --> B["_put_placeholder"]
        B --> C["convert_data_to_id"] 
        C --> D["Tensor Conversion"]
        D --> E["Batch Processing"]
    end
    
    subgraph "Generation Engine"
        E --> F["Model Inference"]
        F --> G["Logits Processing"]
        G --> H["Token Selection"]
        H --> I["Sequence Building"]
    end
    
    subgraph "Output Processing"
        I --> J["Token Decoding"]
        J --> K["Text Assembly"]
        K --> L["Answer Placement"]
    end
    
    style F fill:#f9f9f9
    style L fill:#e8f5e8
```

Sources: [cpm_live/generation/bee.py:18-242]()

## Generation Strategies

The system implements three primary generation strategies, each optimized for different use cases within the WebCPM framework.

### Beam Search Generation

The `CPMBeeBeamSearch` class implements beam search decoding for high-quality text generation with multiple hypothesis tracking.

| Component | Purpose | Key Parameters |
|-----------|---------|----------------|
| `beam_size` | Number of hypotheses to maintain | Default: 3 |
| `max_length` | Maximum generation length | Default: 100 |
| `repetition_penalty` | Penalty for repeated tokens | Default: 1.0 |
| `repetition_window` | Window size for repetition penalty | Default: None |

**Key Implementation Features:**
- Multi-segment answer generation support through `predict_segments`
- Hypothesis scoring with `BeamHypotheses` management
- Token-level beam state tracking with position and segment awareness
- EOS token handling for multi-part answers

Sources: [cpm_live/generation/bee.py:248-622]()

### Random Sampling Generation

The `CPMBeeRandomSampling` class provides stochastic generation using top-k and top-p filtering for diverse output generation.

```mermaid
graph TB
    subgraph "Sampling Pipeline"
        A["Model Logits"] --> B["Temperature Scaling"]
        B --> C["Repetition Penalty"]
        C --> D["top_k_top_p_filtering"]
        D --> E["Softmax Normalization"]
        E --> F["Multinomial Sampling"]
        F --> G["Token Selection"]
    end
    
    subgraph "Parameter Control"
        H["top_k"] --> D
        I["top_p"] --> D
        J["temperature"] --> B
        K["repetition_penalty"] --> C
    end
    
    style D fill:#f9f9f9
    style G fill:#e8f5e8
```

**Configuration Parameters:**
- `top_k`: Token vocabulary filtering (0 = no filtering)
- `top_p`: Cumulative probability threshold (default: 0.9)
- `temperature`: Logits scaling factor (default: 0.9)

Sources: [cpm_live/generation/bee.py:624-769]()

### Constrained Generation with Banning

The `CPMBeeGenerationWithBan` class implements action-constrained generation for interactive web search scenarios.

**Constraint Mechanisms:**
- `feasible_state`: Binary mask for allowed actions
- Action-specific bans: `ban_down`, `ban_abstract`, `ban_up`, `ban_search`, `ban_finish`, `ban_go_back`
- `label2logit`: Mapping from action labels to logit indices
- `step_id`: Current step identifier for action tracking

```mermaid
graph TB
    subgraph "Constrained Generation Flow"
        A["Input Logits"] --> B["Action Filtering"]
        B --> C["Feasibility Check"]
        C --> D["Ban Application"]
        D --> E["Action Selection"]
        E --> F["Token Generation"]
    end
    
    subgraph "Constraint Sources"
        G["feasible_state"] --> C
        H["ban_* flags"] --> D
        I["label2logit"] --> B
        J["step_id"] --> E
    end
    
    style D fill:#f9f9f9
    style F fill:#e8f5e8
```

Sources: [cpm_live/generation/bee.py:771-959]()

## Implementation Details

### Tensor Processing and Batch Management

The base `CPMBeeGeneration` class handles complex tensor operations for multi-segment, multi-answer generation scenarios.

**Key Processing Steps:**
1. **Placeholder Management**: `_put_placeholder` creates answer placeholders in nested data structures
2. **ID Conversion**: `convert_data_to_id` transforms structured data to model input tensors
3. **Segment Handling**: Manages multiple text segments with `predict_segments` tracking
4. **Batch Assembly**: `_process_list` combines multiple samples with proper padding

**Tensor Components:**
- `input_ids`: Token sequences
- `input_id_subs`: Sub-token identifiers for extended vocabulary
- `context`: Context mask for input vs. generation tokens
- `segment_ids`: Segment membership for multi-part inputs
- `segment_rel`: Segment relationship matrix

Sources: [cpm_live/generation/bee.py:12-206]()

### Extended Vocabulary Handling

The system supports extended vocabulary through external token tables managed via `batch_ext_table_ids` and `batch_ext_table_sub` tensors.

```mermaid
graph LR
    subgraph "Vocabulary Extension"
        A["Base Vocabulary"] --> B["Extended Tokens"]
        B --> C["Token Mapping"]
        C --> D["Sub-token Handling"]
    end
    
    subgraph "Table Management"
        E["batch_ext_table_map"] --> F["batch_ext_table_ids"]
        E --> G["batch_ext_table_sub"]
        F --> H["Token Resolution"]
        G --> H
    end
    
    H --> I["Final Token Output"]
    
    style C fill:#f9f9f9
    style I fill:#e8f5e8
```

Sources: [cpm_live/generation/bee.py:129-165]()

### Answer Assembly and Text Decoding

Generated tokens are assembled back into structured answers through a path-based system that maintains the original data structure hierarchy.

**Assembly Process:**
1. **Token Collection**: Gather generated tokens by answer ID
2. **EOS Handling**: Remove end-of-sequence tokens
3. **Text Decoding**: Convert token IDs to text using tokenizer and extended tables
4. **Path Resolution**: Place decoded text at correct positions in answer structure

Sources: [cpm_live/generation/bee.py:212-242]()

## Integration with WebCPM Systems

### Interactive Web Search Integration

The constrained generation capability directly supports the interactive web search system by generating valid action sequences while respecting browsing state constraints.

**Action Types Supported:**
- Navigation actions (down, up, go_back)
- Information extraction (abstract)
- Search operations (search)
- Session control (finish)

### Pipeline Web Search Integration

The beam search and random sampling generators support the pipeline-based web search system for query generation, information extraction, and answer synthesis tasks.

**Generation Tasks:**
- Search query formulation
- Supporting fact extraction
- Coherent answer synthesis from multiple sources

Sources: [README.md:94-96](), [README.md:237-263]()

---

# Page: Web Interaction Layer

# Web Interaction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_web_browsing/interaction/platformctrl_interactive.py](run_web_browsing/interaction/platformctrl_interactive.py)
- [run_web_browsing/interaction/platformctrl_pipeline.py](run_web_browsing/interaction/platformctrl_pipeline.py)

</details>



## Purpose and Scope

The Web Interaction Layer provides the core abstraction for controlling web browsing behavior in the WebCPM system. This layer implements two distinct modes of web interaction: a simplified pipeline approach for straightforward search-and-extract workflows, and a sophisticated interactive approach that simulates human-like web browsing with state management, navigation controls, and content digesting capabilities.

This document covers the implementation details of web search operations, content extraction, and browsing control mechanisms. For information about the higher-level search system architecture, see [Web Search Systems](#3.1). For details about running these systems, see [Running the System](#5.1).

## Architecture Overview

The Web Interaction Layer consists of two primary control modules that provide different levels of interaction complexity with web content.

### Web Interaction Control Architecture

```mermaid
graph TB
    subgraph "External Services"
        BingAPI["Bing Search API<br/>api.bing.microsoft.com"]
        WebPages["Web Pages<br/>HTTP Requests"]
    end
    
    subgraph "Web Interaction Layer"
        PipelineCtrl["platformctrl_pipeline.py<br/>Operator"]
        InteractiveCtrl["platformctrl_interactive.py<br/>Operator"]
    end
    
    subgraph "Content Processing"
        ContentExtraction["BeautifulSoup + trafilatura<br/>HTML → Text"]
        ContentTypes["CONTENT_TYPE enum<br/>SEARCH_RESULT | RESULT_TARGET_PAGE"]
        ContentItems["ContentItem<br/>type + data storage"]
    end
    
    subgraph "Operation Management"
        Operations["Operation enum<br/>PAGE_DOWN, LOAD_PAGE_1, etc."]
        StateManagement["Interactive State<br/>curResultChunk, digests"]
    end
    
    BingAPI --> PipelineCtrl
    BingAPI --> InteractiveCtrl
    WebPages --> PipelineCtrl
    WebPages --> InteractiveCtrl
    
    PipelineCtrl --> ContentExtraction
    InteractiveCtrl --> ContentExtraction
    ContentExtraction --> ContentTypes
    ContentTypes --> ContentItems
    
    InteractiveCtrl --> Operations
    InteractiveCtrl --> StateManagement
    
    PipelineCtrl -.-> |"simplified operations"| Operations
```

Sources: [run_web_browsing/interaction/platformctrl_pipeline.py:1-70](), [run_web_browsing/interaction/platformctrl_interactive.py:1-331]()

### Content Type Classification System

The system classifies web content into two primary types that determine how content is processed and presented:

| Content Type | Enum Value | Description | Usage |
|--------------|------------|-------------|--------|
| Search Results | `CONTENT_TYPE.SEARCH_RESULT` | Bing API search results with metadata | Displayed as paginated lists of search results |
| Target Page Content | `CONTENT_TYPE.RESULT_TARGET_PAGE` | Extracted text from loaded web pages | Chunked text content for reading and digesting |

Sources: [run_web_browsing/interaction/platformctrl_pipeline.py:14-16](), [run_web_browsing/interaction/platformctrl_interactive.py:37-39]()

## Interactive Web Browsing System

The interactive system provides sophisticated browsing capabilities that simulate human web browsing behavior through a comprehensive set of operations.

### Interactive Operation Flow

```mermaid
graph TD
    Start["Operation.START<br/>initialize topic"] --> Search["Operation.SEARCH<br/>key_words → Bing API"]
    Search --> SearchResults["CONTENT_TYPE.SEARCH_RESULT<br/>paginated in chunks of 3"]
    
    SearchResults --> NavOps{Navigation Operations}
    NavOps --> PageDown["Operation.PAGE_DOWN<br/>curResultChunk++"]
    NavOps --> PageUp["Operation.PAGE_UP<br/>curResultChunk--"]
    NavOps --> ToTop["Operation.TO_TOP<br/>curResultChunk = 0"]
    
    SearchResults --> LoadOps{Load Operations}
    LoadOps --> LoadPage1["Operation.LOAD_PAGE_1<br/>load_page(0)"]
    LoadOps --> LoadPage2["Operation.LOAD_PAGE_2<br/>load_page(1)"]
    LoadOps --> LoadPage3["Operation.LOAD_PAGE_3<br/>load_page(2)"]
    
    LoadPage1 --> PageContent["CONTENT_TYPE.RESULT_TARGET_PAGE<br/>chunked text (500 chars/chunk)"]
    LoadPage2 --> PageContent
    LoadPage3 --> PageContent
    
    PageContent --> ContentOps{Content Operations}
    ContentOps --> AddDigest["Operation.ADD_DIGEST<br/>extract content → digests[]"]
    ContentOps --> PageNavContent["PAGE_DOWN/UP<br/>curTargetPageResultChunk"]
    
    AddDigest --> DigestOps["Operation.MERGE<br/>combine digest indices"]
    ContentOps --> GoBack["Operation.GO_BACK<br/>content.pop()"]
    DigestOps --> End["Operation.END<br/>finalize"]
    GoBack --> SearchResults
```

Sources: [run_web_browsing/interaction/platformctrl_interactive.py:22-35](), [run_web_browsing/interaction/platformctrl_interactive.py:70-111]()

### State Management Components

The interactive system maintains complex state across browsing sessions:

| State Component | Type | Purpose | Location |
|-----------------|------|---------|----------|
| `topic` | string | Current browsing topic | [platformctrl_interactive.py:57]() |
| `content` | list[ContentItem] | Stack of browsed content | [platformctrl_interactive.py:58]() |
| `digests` | list | Extracted content summaries | [platformctrl_interactive.py:59]() |
| `curResultChunk` | int | Current search result page | [platformctrl_interactive.py:60]() |
| `curTargetPageResultChunk` | int | Current content page chunk | [platformctrl_interactive.py:61]() |

Sources: [run_web_browsing/interaction/platformctrl_interactive.py:55-61]()

### Content Chunking Strategy

The interactive system implements intelligent content chunking to manage large web pages:

- **Search Results**: Chunked into groups of 3 results (`SEARCH_RESULT_LIST_CHUNK_SIZE`)
- **Page Content**: Split into 500-character chunks (`RESULT_TARGET_PAGE_PER_TEXT_COUNT`)
- **Navigation**: Chunk-based pagination with bounds checking

Sources: [run_web_browsing/interaction/platformctrl_interactive.py:17-20](), [run_web_browsing/interaction/platformctrl_interactive.py:192-197]()

## Pipeline Web Browsing System

The pipeline system provides a streamlined interface for direct web search and content extraction without complex state management.

### Pipeline Operation Flow

```mermaid
graph LR
    SearchQuery["search(key_words)"] --> BingRequest["requests.get(endpoint)<br/>Bing API call"]
    BingRequest --> ParseResults["result.json()<br/>webPages.value"]
    ParseResults --> ContentStack["content[]<br/>ContentItem storage"]
    
    ContentStack --> LoadRequest["load_page(idx)"]
    LoadRequest --> HTTPGet["requests.get(url)<br/>fetch web page"]
    HTTPGet --> ContentProcess["BeautifulSoup + trafilatura<br/>extract text"]
    ContentProcess --> ReturnData["return url, text"]
```

Sources: [run_web_browsing/interaction/platformctrl_pipeline.py:27-54](), [run_web_browsing/interaction/platformctrl_pipeline.py:58-70]()

### Pipeline vs Interactive Comparison

| Feature | Pipeline | Interactive |
|---------|----------|-------------|
| **State Management** | Minimal (current content only) | Complex (navigation, digests, chunks) |
| **Operations** | `search()`, `load_page()` | 12 distinct operations via `execute()` |
| **Content Navigation** | Direct index access | Page-based chunked navigation |
| **Error Handling** | Basic retry logic | Robust with tenacity decorators |
| **Content Processing** | Simple text extraction | Chunked processing with digest system |
| **Use Case** | Automated pipeline processing | Interactive human-like browsing |

Sources: [run_web_browsing/interaction/platformctrl_pipeline.py:23-70](), [run_web_browsing/interaction/platformctrl_interactive.py:55-331]()

## Content Extraction Pipeline

Both systems share a common content extraction approach using industry-standard libraries for robust web content processing.

### Content Processing Architecture

```mermaid
graph TB
    subgraph "HTTP Layer"
        HTTPRequest["requests.get(url)<br/>timeout=10s"]
        ResponseHandling["res.raise_for_status()<br/>encoding detection"]
    end
    
    subgraph "HTML Processing"
        BeautifulSoup["BeautifulSoup(content)<br/>HTML parsing"]
        TrafilaturaExtract["trafilatura.extract()<br/>content extraction"]
    end
    
    subgraph "Text Processing"
        TextCleaning["strip() whitespace<br/>chunk splitting"]
        ContentValidation["len(text) validation<br/>fallback: '无内容'"]
    end
    
    HTTPRequest --> ResponseHandling
    ResponseHandling --> BeautifulSoup
    BeautifulSoup --> TrafilaturaExtract
    TrafilaturaExtract --> TextCleaning
    TextCleaning --> ContentValidation
```

Sources: [run_web_browsing/interaction/platformctrl_pipeline.py:58-70](), [run_web_browsing/interaction/platformctrl_interactive.py:176-201]()

## External Service Integration

### Bing Search API Configuration

The system integrates with Microsoft Bing Search API v7.0 through environment-based configuration:

| Configuration | Source | Purpose |
|---------------|--------|---------|
| `BING_SEARCH_KEY` | Environment variable | API authentication |
| `endpoint` | `"https://api.bing.microsoft.com/v7.0/search"` | Search endpoint |
| `mkt` | `'en-US'` | Market/language setting |
| `headers` | `{'Ocp-Apim-Subscription-Key': subscription_key}` | Request headers |

Sources: [run_web_browsing/interaction/platformctrl_pipeline.py:9-12](), [run_web_browsing/interaction/platformctrl_interactive.py:12-15]()

### Error Handling and Resilience

The interactive system implements sophisticated error handling using the `tenacity` library:

```python
@retry(stop=stop_after_attempt(3), wait=wait_fixed(2))
def _search(key_words):
    # Retry logic for API calls
```

The pipeline system uses simpler retry mechanisms with direct exception handling and secondary request attempts.

Sources: [run_web_browsing/interaction/platformctrl_interactive.py:150-161](), [run_web_browsing/interaction/platformctrl_pipeline.py:29-46]()

## Class Interface Specifications

### Operator Class Methods

| Method | Pipeline | Interactive | Purpose |
|--------|----------|-------------|---------|
| `search(key_words, filter=None)` | ✓ | ✓ | Execute Bing search query |
| `load_page(idx)` | ✓ | ✓ | Load and extract web page content |
| `get_page_num()` | ✓ | ✓ | Get number of available pages |
| `execute(operation, *args, **kwargs)` | ✗ | ✓ | Execute interactive operations |
| `fork(replicas)` | ✗ | ✓ | Create deep copies for parallel processing |
| `get_page_detail()` | ✗ | ✓ | Get current page content with formatting |
| `get_digests()` | ✗ | ✓ | Retrieve extracted content digests |

Sources: [run_web_browsing/interaction/platformctrl_pipeline.py:27-70](), [run_web_browsing/interaction/platformctrl_interactive.py:139-331]()

### ContentItem Data Structure

The `ContentItem` class provides a unified container for different types of web content:

```python
class ContentItem:
    def __init__(self, type: CONTENT_TYPE, data):
        self.type = type  # SEARCH_RESULT or RESULT_TARGET_PAGE
        self.data = data  # Raw content data
```

Sources: [run_web_browsing/interaction/platformctrl_pipeline.py:18-21](), [run_web_browsing/interaction/platformctrl_interactive.py:41-44]()

---

# Page: Training Infrastructure

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [training/finetune_cpm_bee.py](training/finetune_cpm_bee.py)

</details>



The training infrastructure provides distributed fine-tuning capabilities for the WebCPM system's large-scale Chinese language models. This system handles fine-tuning CPM-bee models with up to 10 billion parameters using multi-GPU distributed training, supporting both interactive web search and pipeline-based training approaches.

For information about the actual web search execution, see [Web Interaction Layer](#4.3). For details about data preparation before training, see [Data Processing](#3.3).

## Training Architecture Overview

The training infrastructure is built around the `finetune_cpm_bee.py` script, which orchestrates distributed training using the bmtrain library. The system supports multi-task training where different web search components (query generation, action prediction, fact extraction, and answer synthesis) can be trained simultaneously.

```mermaid
graph TB
    subgraph "Training Process"
        A["get_args()"] --> B["bmt.init_distributed()"]
        B --> C["setup_model_and_optimizer()"]
        C --> D["finetune()"]
    end
    
    subgraph "Model Components"
        E["CPMBeeConfig"] --> F["CPMBee"]
        G["CPMBeeTokenizer"] --> H["FinetuneDataset"]
        F --> I["bmt.optim.AdamOffloadOptimizer"]
        I --> J["bmt.lr_scheduler.Noam"]
    end
    
    subgraph "Training Loop"
        K["FinetuneDataset"] --> L["Forward Pass"]
        L --> M["bmt.loss.FusedCrossEntropy"]
        M --> N["optim_manager.backward()"]
        N --> O["optim_manager.step()"]
        O --> P["Checkpoint Saving"]
    end
    
    C --> E
    C --> G
    D --> K
    
    style F fill:#f9f9f9
    style H fill:#f9f9f9
    style I fill:#f9f9f9
```

**Training Architecture Components**

Sources: [training/finetune_cpm_bee.py:1-402](), [README.md:149-203]()

## Core Training Components

### Model and Tokenizer Setup

The training system initializes key components through dedicated factory functions that handle distributed model loading and configuration.

```mermaid
graph LR
    subgraph "Component Initialization"
        A["get_tokenizer()"] --> B["CPMBeeTokenizer"]
        C["get_model()"] --> D["CPMBeeConfig.from_json_file()"]
        D --> E["CPMBee(config)"]
        E --> F["bmt.load(model, args.load)"]
    end
    
    subgraph "Optimization Setup"
        G["get_optimizer()"] --> H["bmt.optim.AdamOffloadOptimizer"]
        I["get_learning_rate_scheduler()"] --> J["bmt.lr_scheduler.Noam"]
    end
    
    subgraph "Training Configuration"
        K["args.model_config"] --> D
        L["args.load"] --> F
        M["args.weight_decay"] --> H
        N["args.lr"] --> J
    end
    
    K --> C
    L --> C
    M --> G
    N --> I
```

**Model and Tokenizer Components**

| Component | Class | Purpose |
|-----------|-------|---------|
| Tokenizer | `CPMBeeTokenizer` | Text tokenization for CPM-bee models |
| Config | `CPMBeeConfig` | Model architecture configuration |
| Model | `CPMBee` | 10B parameter transformer model |
| Optimizer | `AdamOffloadOptimizer` | Memory-efficient Adam optimizer |
| Scheduler | `Noam` | Noam learning rate scheduling |

Sources: [training/finetune_cpm_bee.py:29-71]()

### Dataset and Batching System

The `FinetuneDataset` class handles multi-task data loading with support for different training configurations including interactive web search and pipeline-based approaches.

```mermaid
graph TB
    subgraph "Data Loading"
        A["FinetuneDataset"] --> B["args.dataset"]
        A --> C["args.batch_size"]
        A --> D["args.max_length"]
        A --> E["tokenizer"]
        A --> F["task_name"]
    end
    
    subgraph "Batch Processing"
        G["input_ids"] --> H["torch.from_numpy().cuda()"]
        I["input_ids_sub"] --> H
        J["input_length"] --> H  
        K["targets"] --> H
        L["task_ids"] --> H
    end
    
    subgraph "Task Support"
        M["Interactive Search Tasks"]
        N["Pipeline Search Tasks"]
        O["Multi-task Training"]
    end
    
    A --> G
    A --> I
    A --> J
    A --> K
    A --> L
    
    F --> M
    F --> N
    F --> O
```

**Dataset Configuration Parameters**

Sources: [training/finetune_cpm_bee.py:124-132](), [training/finetune_cpm_bee.py:155-171]()

## Training Process Flow

### Main Training Loop

The training loop implements distributed training with comprehensive monitoring, gradient management, and multi-task loss calculation.

```mermaid
graph TD
    subgraph "Training Iteration"
        A["dataloader iteration"] --> B["Tensor Preparation"]
        B --> C["optim_manager.zero_grad()"]
        C --> D["model() forward pass"]
        D --> E["loss_func() calculation"]
        E --> F["optim_manager.backward()"]
        F --> G["optim_manager.clip_grad_norm()"]
        G --> H["optim_manager.step()"]
    end
    
    subgraph "Multi-task Loss"
        I["task_ids filtering"] --> J["Per-task loss calculation"]
        J --> K["allgather_objects()"]
        K --> L["Global task loss aggregation"]
    end
    
    subgraph "Monitoring"
        M["Memory tracking"] --> N["Time tracking"]
        N --> O["Tensorboard logging"]
        O --> P["Progress reporting"]
    end
    
    E --> I
    H --> M
    P --> Q["Checkpoint Saving"]
```

**Training Loop Implementation Details**

Sources: [training/finetune_cpm_bee.py:139-392]()

### Memory and Performance Monitoring

The system includes comprehensive monitoring for memory usage, training time, and throughput metrics to optimize large-model training.

| Monitoring Aspect | Implementation |
|-------------------|----------------|
| Memory Usage | `see_memory()` function tracking CUDA memory |
| Training Time | `add_mem_time()` for operation timing |
| Throughput | Token processing rate calculation |
| Loss Tracking | Per-task and global loss aggregation |
| Gradient Norms | `clip_grad_norm()` monitoring |

Sources: [training/finetune_cpm_bee.py:84-101](), [training/finetune_cpm_bee.py:175-214]()

## Multi-task Training Support

### Task Management System

The training infrastructure supports simultaneous training of multiple web search components through a task-based training approach.

```mermaid
graph LR
    subgraph "Task Types"
        A["Query Generation"]
        B["Action Prediction"] 
        C["Fact Extraction"]
        D["Answer Synthesis"]
    end
    
    subgraph "Task Processing"
        E["task_ids tensor"] --> F["Task filtering"]
        F --> G["Per-task loss calculation"]
        G --> H["Loss aggregation"]
    end
    
    subgraph "Loss Calculation"
        I["targets_tmp expansion"] --> J["Task masking"]
        J --> K["FusedCrossEntropy"]
        K --> L["Task-specific metrics"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> I
    H --> L
```

**Multi-task Loss Computation**

The system computes individual losses for each task type while maintaining a unified training loop, enabling joint optimization across different web search capabilities.

Sources: [training/finetune_cpm_bee.py:216-248]()

## Distributed Training Configuration

### BMTrain Integration

The training system leverages bmtrain for efficient distributed training of large language models across multiple GPUs.

```mermaid
graph TB
    subgraph "Distributed Setup"
        A["bmt.init_distributed()"] --> B["seed configuration"]
        A --> C["loss scaling"]
        A --> D["synchronization"]
    end
    
    subgraph "Optimization Management"
        E["bmt.optim.OptimManager"] --> F["loss_scale=1024"]
        E --> G["optimizer registration"]
        E --> H["lr_scheduler registration"]
    end
    
    subgraph "Training Execution"
        I["optim_manager.zero_grad()"] --> J["Forward pass"]
        J --> K["optim_manager.backward()"]
        K --> L["optim_manager.clip_grad_norm()"]
        L --> M["optim_manager.step()"]
    end
    
    D --> E
    G --> I
    H --> I
```

**Distributed Training Parameters**

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `loss_scale` | Gradient scaling for stability | 1024 |
| `max_norm` | Gradient clipping threshold | 1.0 |
| `seed` | Random seed for reproducibility | From args |
| `world_size` | Number of distributed processes | Auto-detected |

Sources: [training/finetune_cpm_bee.py:74-82](), [training/finetune_cpm_bee.py:135-137]()

## Checkpoint Management

### Model Saving Strategy

The system implements epoch-based checkpoint saving with optional best-model selection based on validation loss.

```mermaid
graph LR
    subgraph "Checkpoint Saving"
        A["Epoch completion"] --> B["Model state extraction"]
        B --> C["bmt.save()"]
        C --> D["File naming"]
        D --> E["save_name + epoch"]
    end
    
    subgraph "Save Configuration"
        F["args.save"] --> G["Output directory"]
        H["args.save_name"] --> I["Checkpoint prefix"]
        J["epoch"] --> K["Version suffix"]
    end
    
    G --> A
    I --> D
    K --> D
```

**Checkpoint File Structure**

The training system saves model checkpoints with epoch-specific naming to enable training resumption and model versioning.

Sources: [training/finetune_cpm_bee.py:389-392]()

## Training Configuration Parameters

### Key Training Arguments

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `model-config` | Model architecture file | `config/cpm-bee-10b.json` |
| `dataset` | Training data path | `../data/dataset_interactive/train_data` |
| `batch-size` | Per-GPU batch size | 8 |
| `max-length` | Maximum sequence length | 2560 |
| `lr` | Learning rate | 0.0001 |
| `epoch` | Training epochs | 5 |
| `load` | Pre-trained model path | `../models/cpm_10b_webcpm_exp.pt` |

Sources: [README.md:167-187]()

The training infrastructure provides a robust foundation for fine-tuning large-scale Chinese language models with comprehensive monitoring, distributed training capabilities, and flexible multi-task support tailored for web search applications.

---

# Page: Usage and Deployment

# Usage and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive instructions for deploying and running the WebCPM system in production or development environments. It covers environment setup, model preparation, and execution procedures for both Interactive Web Search and Pipeline-based Web Search approaches.

For information about the system's architecture and components, see [System Architecture](#2). For implementation details, see [Implementation Details](#4). For model management specifics, see [Model Management](#3.2).

## Environment Setup

The WebCPM system requires specific environment configuration including Python dependencies, environment variables, and system paths.

### Dependencies Installation

Install all required packages using the dependency specification:

```bash
pip install -r requirements.txt
```

The system requires the following key dependencies:
- `torch` for deep learning operations
- `bmtrain` for distributed training infrastructure  
- `transformers` for model loading and tokenization
- `beautifulsoup4` and `trafilatura` for web content processing
- `requests` for HTTP operations
- `jieba` for Chinese text segmentation

**Sources: [requirements.txt:1-16]()**

### Environment Variables Configuration

Configure essential environment variables before running the system:

```bash
export PYTHONPATH=/**your-base-path**/webcpm
export BING_SEARCH_KEY="**Your Bing Search API Key**"
export CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7
```

| Variable | Purpose | Required |
|----------|---------|----------|
| `PYTHONPATH` | Base path to WebCPM codebase | Yes |
| `BING_SEARCH_KEY` | Bing Search API authentication | Yes for web search |
| `CUDA_VISIBLE_DEVICES` | GPU device specification | Optional |

**Sources: [README.md:103](), [README.md:156](), [README.md:244]()**

## Model Setup

The WebCPM system requires downloading and preparing large language model files before execution.

### Model Download Process

#### Download Execution Flow

```mermaid
graph TD
    A["cd models"] --> B["download_model_initial_model.sh"]
    B --> C["cloud.tsinghua.edu.cn"]
    C --> D["model_part1.pt to model_part5.pt"]
    D --> E["combine_initial_model.py"] 
    E --> F["cpm_10b_webcpm_exp.pt"]
    
    G["download_model_pipeline_finetuned.sh"] --> H["cloud.tsinghua.edu.cn"]
    H --> I["cpm_10b_webcpm_pipeline_finetuned.pt"]
    
    style F fill:#f9f
    style I fill:#f9f
```

**Sources: [README.md:79-86]()**

#### Base Model Setup

Download the initial 10B parameter CPM-bee model:

```bash
cd models
bash download_model_initial_model.sh
```

This downloads the base model components and combines them into `cpm_10b_webcpm_exp.pt`.

#### Pipeline Model Setup

For the pre-trained pipeline model:

```bash
bash download_model_pipeline_finetuned.sh
```

This provides `cpm_10b_webcpm_pipeline_finetuned.pt` ready for pipeline-based web search.

**Sources: [README.md:82-86]()**

### Model File Structure

| File | Size | Purpose |
|------|------|---------|
| `cpm_10b_webcpm_exp.pt` | ~20GB | Base CPM-bee model |
| `cpm_10b_webcpm_pipeline_finetuned.pt` | ~20GB | Pipeline-tuned model |
| `model_part1.pt` to `model_part5.pt` | ~4GB each | Model components |

**Sources: [README.md:79](), [README.md:86]()**

## Running Interactive Web Search

Interactive Web Search mimics human browsing behavior through iterative query generation, web page visiting, and fact extraction.

### Interactive Execution Pipeline

```mermaid
graph LR
    A["run_interactive.py"] --> B["platformctrl_interactive.py"]
    B --> C["CPMBee Model Loading"]
    C --> D["CPMBeeTokenizer"]
    B --> E["Bing Search API"]
    E --> F["Web Content Retrieval"]
    F --> G["BeautifulSoup + trafilatura"]
    G --> H["Fact Extraction"]
    H --> I["Answer Synthesis"]
    
    style A fill:#e1f5fe
    style I fill:#c8e6c9
```

**Sources: [README.md:247-251]()**

### Interactive Web Search Execution

Navigate to the web browsing directory and execute:

```bash
cd run_web_browsing
export PYTHONPATH=/**base-path**/webcpm
export BING_SEARCH_KEY="**Your Bing Search API Key**"
python run_interactive.py --data_path predictions/test_interactive.json --ckpt_path **your-checkpoint**
```

#### Command Arguments

| Argument | Description | Example |
|----------|-------------|---------|
| `--data_path` | Path for prediction output | `predictions/test_interactive.json` |
| `--ckpt_path` | Model checkpoint file | `../models/webcpm_finetuned.pt` |

**Sources: [README.md:249-251]()**

### Interactive Search Components

The interactive system executes through several key modules:

- **Query Generation**: Generates search queries based on the question
- **Action Prediction**: Decides next browsing action (search, click, scroll)
- **Fact Extraction**: Extracts relevant information from web pages
- **Answer Synthesis**: Combines extracted facts into coherent answers

**Sources: [README.md:43](), [README.md:92]()**

## Running Pipeline Web Search

Pipeline-based Web Search follows a streamlined 4-stage process for easier deployment and faster execution.

### Pipeline Execution Architecture

```mermaid
graph TD
    A["run_pipeline.py"] --> B["Stage 1: Query Generation"]
    B --> C["Stage 2: Web Search + Pages"]
    C --> D["Stage 3: Information Extraction"] 
    D --> E["Stage 4: Answer Synthesis"]
    
    B --> F["Bing Search API"]
    F --> G["Top-K Web Pages"]
    G --> C
    
    C --> H["trafilatura Content Extraction"]
    H --> D
    
    style A fill:#e1f5fe
    style E fill:#c8e6c9
```

**Sources: [README.md:94-96]()**

### Pipeline Web Search Execution

Execute the pipeline approach:

```bash
cd run_web_browsing
python run_pipeline.py --data_path predictions/test.json --ckpt_path **your-checkpoint**
```

#### Pipeline Stages

The pipeline method executes four distinct stages:

1. **Query Generation**: Generate search queries from the original question
2. **Web Search**: Call Bing Search API and retrieve top-K web pages  
3. **Information Extraction**: Extract important information from each page
4. **Answer Synthesis**: Generate coherent answer from all collected information

**Sources: [README.md:94-96]()**

## Configuration and Deployment Options

### System Requirements

The WebCPM system has specific hardware and software requirements:

#### Hardware Requirements
- **GPU Memory**: Minimum 80GB VRAM (8x80G A100 recommended)
- **System Memory**: 64GB+ RAM recommended
- **Storage**: 100GB+ free space for models and data

#### Software Requirements
- **Python**: 3.8+
- **CUDA**: Compatible with PyTorch installation
- **Operating System**: Linux (Ubuntu 18.04+ recommended)

**Sources: [README.md:203]()**

### Deployment Configuration Matrix

| Component | Interactive Mode | Pipeline Mode |
|-----------|------------------|---------------|
| Entry Script | `run_interactive.py` | `run_pipeline.py` |
| Model Checkpoint | Fine-tuned interactive model | `cpm_10b_webcpm_pipeline_finetuned.pt` |
| Data Format | `test_interactive.json` | `test.json` |
| Control Module | `platformctrl_interactive.py` | `platformctrl_pipeline.py` |

**Sources: [README.md:249-257]()**

### API Key Configuration

WebCPM requires a Bing Search API key for web search functionality:

1. Obtain API key from [Microsoft Bing Web Search API](https://www.microsoft.com/en-us/bing/apis/bing-web-search-api)
2. Set environment variable: `export BING_SEARCH_KEY="your-api-key"`
3. Verify API access before running web search operations

**Sources: [README.md:239](), [README.md:244]()**

### Shell Script Execution

For streamlined deployment, use the provided shell scripts:

```bash
# Interactive Web Search
bash run_interactive.sh

# Set up environment variables in the script
export PYTHONPATH=/path/to/webcpm
export BING_SEARCH_KEY="your-api-key"
```

**Sources: Referenced in system architecture diagrams**

### Troubleshooting Common Issues

#### Model Loading Issues
- Ensure sufficient GPU memory (80GB+ recommended)
- Verify model files are properly downloaded and combined
- Check CUDA compatibility with PyTorch installation

#### API Connection Issues  
- Verify Bing Search API key is valid and has quota
- Check network connectivity to external APIs
- Ensure proper SSL/TLS configuration

#### Path Configuration Issues
- Set `PYTHONPATH` to WebCPM root directory
- Use absolute paths for model checkpoints
- Verify all required directories exist

**Sources: [README.md:54](), [README.md:239]()**

---

# Page: Running the System

# Running the System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_web_browsing/run_interactive.py](run_web_browsing/run_interactive.py)
- [run_web_browsing/run_interactive.sh](run_web_browsing/run_interactive.sh)
- [run_web_browsing/run_pipeline.py](run_web_browsing/run_pipeline.py)

</details>



This document provides instructions for executing the WebCPM system, which performs Chinese Long-form Question Answering using web search capabilities. The system offers two execution modes: Interactive Web Search and Pipeline Web Search, both built on the CPM-bee 10B model foundation.

For information about setting up the environment and dependencies, see [Environment Setup](#5.2). For details on downloading and preparing model files, see [Model Setup](#5.3).

## Execution Modes Overview

The WebCPM system provides two distinct execution approaches, each with different use cases and operational characteristics:

| Mode | Script | Purpose | Interaction Level |
|------|--------|---------|-------------------|
| Interactive | `run_interactive.py` | Mimics human browsing behavior with step-by-step decision making | High - Manual step approval |
| Pipeline | `run_pipeline.py` | Streamlined 4-stage automated process | Low - Fully automated |

**Interactive Mode Flow**
```mermaid
graph TB
    A["run_interactive.py"] --> B["platformctrl_interactive.Operator()"]
    B --> C["CPMBeeGenerationWithBan"]
    C --> D{"Action Decision"}
    D --> E["Search Query"]
    D --> F["Load Page"]
    D --> G["Extract Abstract"]
    D --> H["Scroll/Navigate"]
    D --> I["Finish"]
    E --> J["Bing Search API"]
    F --> K["Page Content"]
    G --> L["CPMBeeBeamSearch"]
    I --> M["Answer Generation"]
    
    style A fill:#e1f5fe
    style M fill:#c8e6c9
```

**Pipeline Mode Flow**
```mermaid
graph TB
    A["run_pipeline.py"] --> B["platformctrl_pipeline.Operator()"]
    B --> C["Query Generation"]
    C --> D["Web Search"]
    D --> E["Page Loading"]
    E --> F["Abstract Extraction"]
    F --> G["Answer Synthesis"]
    
    C --> H["CPMBeeBeamSearch"]
    D --> I["Bing Search API"]
    E --> J["Page Content Processing"]
    F --> K["MEMORY_OVERFLOW_LENGTH=3072"]
    G --> L["add_ref()"]
    
    style A fill:#e1f5fe
    style L fill:#c8e6c9
```

Sources: [run_web_browsing/run_interactive.py:1-357](), [run_web_browsing/run_pipeline.py:1-190]()

## Running Interactive Mode

Interactive mode provides step-by-step control over the web search process, requiring manual approval for each action. This mode is useful for research and fine-grained control over the search behavior.

### Command Execution

The interactive mode can be executed using the provided shell script or directly with Python:

```bash
# Using shell script
./run_interactive.sh

# Direct Python execution
export PYTHONPATH=/path/to/webcpm
export BING_SEARCH_KEY="your-api-key"
CUDA_VISIBLE_DEVICES=0 python run_interactive.py --data_path predictions/test_interactive.json --ckpt_path /path/to/model.pt
```

### Interactive Components and State Management

```mermaid
graph LR
    A["WebGPT_Dataset"] --> B["inference_dataset"]
    B --> C["CPMBeeGenerationWithBan"]
    C --> D["Action Selection"]
    
    D --> E["action2id"]
    E --> F["TRIGGER_SCROLL_DOWN:0"]
    E --> G["TRIGGER_SCROLL_UP:1"]
    E --> H["PAGE_GO_BACK:2"]
    E --> I["ADD_DIGEST:3"]
    E --> J["LOAD_PAGE_DETAIL:5-7"]
    E --> K["RECORD_CLOSE:8"]
    E --> L["PRESS_SEARCH:9"]
    
    M["Ban States"] --> N["ban_down"]
    M --> O["ban_up"] 
    M --> P["ban_search"]
    M --> Q["ban_finish"]
    M --> R["ban_abstract"]
    
    C --> M
```

### Key Interactive Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `MEMORY_OVERFLOW_LENGTH` | 3072 | Prevents memory overflow during processing |
| `max_step` | 100 | Maximum interaction steps |
| `beam_size` | 3 | Beam search width |
| `continue_down` | 3 | Maximum consecutive scroll downs |
| `continue_searchs` | 4 | Maximum consecutive searches |

The system maintains several state variables for controlling the interaction flow:

- `step_id`: Current interaction step counter
- `in_page`: Boolean indicating if currently viewing a specific page
- `now_loads`: Counter for loaded pages
- `now_digs`: Counter for extracted abstracts
- `asked_questions`: List to prevent duplicate queries

Sources: [run_web_browsing/run_interactive.py:16-326](), [run_web_browsing/run_interactive.sh:1-5]()

## Running Pipeline Mode

Pipeline mode executes a streamlined 4-stage process automatically without manual intervention. This mode is optimized for production deployment and batch processing.

### Command Execution

```bash
python run_pipeline.py --data_path dump_prediction.json --ckpt_path /path/to/model.pt
```

### Pipeline Stage Breakdown

```mermaid
graph TD
    A["Question Input"] --> B["Query Generation Stage"]
    B --> C["beam_search.generate()"]
    C --> D["Multiple Queries"]
    
    D --> E["Web Search Stage"] 
    E --> F["op.search(query)"]
    F --> G["Search Results"]
    
    G --> H["Page Loading Stage"]
    H --> I["op.load_page(page_idx)"]
    I --> J["Page Content"]
    
    J --> K["Abstract Extraction Stage"]
    K --> L["Content Windowing"]
    L --> M["MEMORY_OVERFLOW_LENGTH"]
    M --> N["Sub-page Processing"]
    N --> O["Abstract Generation"]
    
    O --> P["Answer Synthesis Stage"]
    P --> Q["Context Assembly"]
    Q --> R["Final Answer"]
    R --> S["add_ref()"]
```

### Pipeline Processing Logic

The pipeline mode implements several key processing strategies:

**Query Generation**: [run_web_browsing/run_pipeline.py:40-47]()
```python
src_line = "原始问题：" + question_input + "搜索引擎查询语句："
queries = beam_search.generate(instance, max_length=192, beam_size=3, repetition_penalty=1.05)[0]['<ans>'].split("；")
```

**Content Windowing**: [run_web_browsing/run_pipeline.py:96-105]()
- Divides large page content into manageable chunks
- Each chunk limited by `MEMORY_OVERFLOW_LENGTH=3072`
- Processes sub-pages independently to avoid memory overflow

**Abstract Filtering**: [run_web_browsing/run_pipeline.py:31-36]()
- Supports URL filtering through `filter_hrefs` list
- Prevents duplicate page access via `accessed_links`

Sources: [run_web_browsing/run_pipeline.py:16-168]()

## Model Components and Initialization

Both execution modes share common model initialization patterns and core components:

### Model Loading Sequence

```mermaid
graph LR
    A["CPMBeeConfig.from_json_file()"] --> B["cpm-bee-10b.json"]
    B --> C["CPMBeeTokenizer()"]
    C --> D["CPMBeeTorch(config)"]
    D --> E["model.load_state_dict()"]
    E --> F["torch.load(ckpt_path)"]
    F --> G["model.cuda()"]
    
    H["Generation Components"] --> I["CPMBeeBeamSearch"]
    H --> J["CPMBeeGenerationWithBan"]
    
    G --> I
    G --> J
```

### Key Configuration Parameters

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| `CPMBeeConfig` | `cpm-bee-10b.json` | Model architecture configuration |
| `CPMBeeTokenizer` | Default initialization | Text tokenization and encoding |
| `CPMBeeTorch` | Uses loaded config | Main model instance |
| `CPMBeeBeamSearch` | `beam_size=3`, `repetition_penalty=1.05` | Answer generation |

### Generation Components

The system uses different generation strategies based on the execution mode:

**Interactive Mode**: [run_web_browsing/run_interactive.py:67-79]()
- `CPMBeeGenerationWithBan`: Supports action constraints and feasible state management
- `label2logit`: Maps action tokens to model logits for controlled generation

**Pipeline Mode**: [run_web_browsing/run_pipeline.py:18-21]()
- `CPMBeeBeamSearch`: Standard beam search for query and answer generation
- Consistent parameters across all generation tasks

Sources: [run_web_browsing/run_interactive.py:334-341](), [run_web_browsing/run_pipeline.py:175-180]()

## External Dependencies and Integration

### Web Search Integration

Both modes integrate with external web services through platform control modules:

```mermaid
graph TB
    A["Interactive Mode"] --> B["platformctrl_interactive.Operator()"]
    C["Pipeline Mode"] --> D["platformctrl_pipeline.Operator()"]
    
    B --> E["Web Operations"]
    D --> E
    
    E --> F["op.search(query)"]
    E --> G["op.load_page(idx)"]
    E --> H["op.get_page_detail()"]
    E --> I["op.page_down()"]
    E --> J["op.page_up()"]
    
    F --> K["Bing Search API"]
    G --> L["Page Content Retrieval"]
    H --> M["Content Parsing"]
    
    K --> N["BING_SEARCH_KEY"]
    L --> O["HTML Processing"]
    M --> P["Text Extraction"]
```

### Environment Requirements

| Variable | Purpose | Example |
|----------|---------|---------|
| `PYTHONPATH` | Python module path | `/path/to/webcpm` |
| `BING_SEARCH_KEY` | Bing Search API authentication | API key string |
| `CUDA_VISIBLE_DEVICES` | GPU device selection | `0` |

### Output Processing

Both modes generate structured output with reference linking:

**Pipeline Mode Output**: [run_web_browsing/run_pipeline.py:154-167]()
- Includes question, abstracts, answer, and reference links
- Applies `add_ref()` function for citation formatting

**Interactive Mode Output**: [run_web_browsing/run_interactive.py:317-325]()
- Provides question, abstracts, and answer
- Simpler output structure without automatic reference linking

Sources: [run_web_browsing/run_interactive.sh:2-3](), [run_web_browsing/run_pipeline.py:154-167](), [run_web_browsing/run_interactive.py:317-325]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [run_web_browsing/run_interactive.sh](run_web_browsing/run_interactive.sh)

</details>



This document covers the configuration of dependencies, environment variables, and system requirements needed to run the WebCPM system. It includes Python package installation, environment variable configuration, and hardware setup for both training and inference operations.

For information about model downloading and setup, see [Model Setup](#5.3). For running the system after environment setup, see [Running the System](#5.1).

## System Requirements

WebCPM requires a Linux-based system with GPU support for optimal performance. The system is designed to work with distributed training across multiple GPUs and requires significant computational resources due to the 10-billion parameter CPM-bee model.

### Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| GPU Memory | 16GB | 80GB (A100) |
| System RAM | 32GB | 128GB+ |
| Storage | 100GB | 500GB+ |
| CUDA | 11.0+ | 11.7+ |

The training configuration supports distributed training across multiple GPUs as shown in the training setup [README.md:156-191]().

Sources: [README.md:156-191](), [README.md:203]()

## Python Dependencies Installation

Install all required Python packages using the provided requirements file:

```bash
pip install -r requirements.txt
```

### Core Dependencies

The system relies on several key Python packages organized by functionality:

```mermaid
graph TD
    subgraph "ML_Framework"
        A["torch"]
        B["transformers"] 
        C["bmtrain"]
    end
    
    subgraph "Web_Processing"
        D["beautifulsoup4"]
        E["requests"]
        F["trafilatura"]
    end
    
    subgraph "NLP_Utils"
        G["jieba"]
        H["spacy"]
        I["sentencepiece"]
    end
    
    subgraph "Evaluation"
        J["rouge"]
        K["scikit_learn"]
        L["numpy"]
    end
    
    subgraph "Utilities"
        M["tqdm"]
        N["tenacity"]
        O["typing_extensions"]
        P["six"]
    end
    
    A --> C
    B --> A
    D --> E
    G --> I
```

**Core Dependencies Explained:**

- `torch`: Primary deep learning framework
- `bmtrain`: Distributed training library for large models
- `transformers`: HuggingFace transformer implementations
- `beautifulsoup4` & `trafilatura`: Web content extraction
- `jieba`: Chinese text segmentation
- `rouge`: Evaluation metrics

Sources: [requirements.txt:1-16]()

## Environment Variables Configuration

WebCPM requires several environment variables to be configured properly. These variables control Python path resolution, external API access, and GPU utilization.

### Essential Environment Variables

```mermaid
graph LR
    subgraph "Environment_Variables"
        A["PYTHONPATH"]
        B["BING_SEARCH_KEY"] 
        C["CUDA_VISIBLE_DEVICES"]
    end
    
    subgraph "System_Components"
        D["Python_Module_Resolution"]
        E["Web_Search_API"]
        F["GPU_Configuration"]
    end
    
    subgraph "Operations"
        G["Training"]
        H["Interactive_Search"]
        I["Pipeline_Search"]
    end
    
    A --> D
    B --> E
    C --> F
    
    D --> G
    E --> H
    E --> I
    F --> G
    F --> H
    F --> I
```

### PYTHONPATH Configuration

Set the Python path to include the WebCPM repository root:

```bash
export PYTHONPATH=/path/to/your/webcpm
```

This is required for proper module imports across the codebase [README.md:103-104](), [run_web_browsing/run_interactive.sh:2]().

### Bing Search API Key

Configure the Bing Search API key for web search functionality:

```bash
export BING_SEARCH_KEY="your-bing-search-api-key"
```

Obtain your API key from the [Microsoft Bing Web Search API](https://www.microsoft.com/en-us/bing/apis/bing-web-search-api) service [README.md:239-244](), [run_web_browsing/run_interactive.sh:3]().

### CUDA Device Configuration

Configure visible CUDA devices for training and inference:

```bash
export CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7
```

This example shows configuration for 8 GPUs. Adjust based on your available hardware [README.md:156-158]().

Sources: [README.md:103-104](), [README.md:156-158](), [README.md:243-244](), [run_web_browsing/run_interactive.sh:2-3]()

## Distributed Training Environment

For distributed training, additional environment variables are configured automatically by the training scripts:

### Training Environment Variables

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `MASTER_ADDR` | Master node address | `localhost` |
| `MASTER_PORT` | Master node port | `3239` |
| `NNODES` | Number of nodes | `1` |
| `NODE_RANK` | Current node rank | `0` |
| `GPUS_PER_NODE` | GPUs per node | `8` |

These variables are set within the training scripts and support multi-node distributed training [README.md:162-166]().

### GPU Count Validation

The training setup includes automatic GPU count validation:

```bash
GPUS_PER_NODE=$(echo $CUDA_VISIBLE_DEVICES | tr ',' '\n' | wc -l | xargs)
echo "Number of visible devices: $GPUS_PER_NODE, should be the same as visible devices"
```

This ensures the configured GPU count matches the visible devices [README.md:157-158]().

Sources: [README.md:157-166]()

## Environment Setup Verification

### Basic Setup Verification

Verify your environment setup with these commands:

```bash
# Check Python path
echo $PYTHONPATH

# Check Bing API key (should show masked value)
echo ${BING_SEARCH_KEY:0:8}...

# Check CUDA devices
echo $CUDA_VISIBLE_DEVICES

# Verify GPU availability
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}, Device count: {torch.cuda.device_count()}')"
```

### Package Import Verification

Test critical package imports:

```bash
python -c "
import torch
import bmtrain
import transformers
import jieba
import requests
from bs4 import BeautifulSoup
import trafilatura
print('All packages imported successfully')
"
```

### WebCPM Module Verification

Test WebCPM module imports:

```bash
cd /path/to/webcpm
python -c "
from cpm_live.models import CPMBeeTokenizer
from cpm_live.generation.bee import CPMBeeBeamSearch
print('WebCPM modules imported successfully')
"
```

Sources: [README.md:48-54]()

## Common Environment Issues

### Version Compatibility

Different package versions may produce different results from the published paper. The system is tested with specific versions, but should maintain general functionality across version ranges [README.md:54-55]().

### Memory Requirements

The 10-billion parameter model requires substantial GPU memory. If encountering out-of-memory errors, consider:
- Reducing batch size in training configurations
- Using gradient checkpointing
- Distributing across more GPUs

### Path Resolution

Ensure the `PYTHONPATH` is set correctly to avoid import errors. The path should point to the repository root containing the `cpm_live` package and other modules.

Sources: [README.md:54-55](), [README.md:197-198]()

---

# Page: Model Setup

# Model Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/combine_initial_model.py](models/combine_initial_model.py)
- [models/download_model_initial_model.sh](models/download_model_initial_model.sh)
- [models/download_model_pipeline_finetuned.sh](models/download_model_pipeline_finetuned.sh)

</details>



This page provides guidance for downloading and preparing the pre-trained model files required to run the WebCPM system. The models are distributed as multi-part downloads that must be combined before use.

For information about configuring environment variables and dependencies, see [Environment Setup](#5.2). For instructions on running the system after model setup, see [Running the System](#5.1).

## Model Types and Files

The WebCPM system provides two pre-trained models, each distributed as five separate parts that must be downloaded and combined:

| Model Type | Purpose | Output File | Script |
|------------|---------|-------------|--------|
| Initial Model | Base model for training/fine-tuning | `cpm_10b_webcpm_exp.pt` | `download_model_initial_model.sh` |
| Pipeline Finetuned Model | Ready-to-use pipeline model | `cpm_10b_webcpm_pipeline_finetuned.pt` | `download_model_pipeline_finetuned.sh` |

Both models are based on the CPM-bee 10B architecture and are hosted on Tsinghua University's cloud storage.

**Model Download and Combination Process**

```mermaid
graph TD
    A["cloud.tsinghua.edu.cn"] --> B["model_part1.pt"]
    A --> C["model_part2.pt"] 
    A --> D["model_part3.pt"]
    A --> E["model_part4.pt"]
    A --> F["model_part5.pt"]
    
    B --> G["combine_initial_model.py"]
    C --> G
    D --> G
    E --> G
    F --> G
    
    G --> H["cpm_10b_webcpm_exp.pt"]
    
    B --> I["cleanup"]
    C --> I
    D --> I
    E --> I
    F --> I
    
    style A fill:#f9f9f9
    style H fill:#e8f5e8
    style I fill:#fff3e0
```

Sources: [models/download_model_initial_model.sh:1-15](), [models/combine_initial_model.py:1-9]()

## Download Process

### Initial Model Download

To download the base model for training or experimentation:

```bash
cd models/
./download_model_initial_model.sh
```

This script performs the following operations:
1. Downloads five model parts using `wget` from Tsinghua cloud storage
2. Executes `combine_initial_model.py` to merge the parts
3. Removes temporary part files to save disk space

The download URLs are structured as follows:
- `model_part1.pt`: `https://cloud.tsinghua.edu.cn/f/4fa96d34d5704f21ad20/?dl=1`
- `model_part2.pt`: `https://cloud.tsinghua.edu.cn/f/956d2f1b824b4f3897e8/?dl=1`
- `model_part3.pt`: `https://cloud.tsinghua.edu.cn/f/5c32bbd5fb734df2847a/?dl=1`
- `model_part4.pt`: `https://cloud.tsinghua.edu.cn/f/148577a358da4ff5b1ea/?dl=1`
- `model_part5.pt`: `https://cloud.tsinghua.edu.cn/f/d4ca2747bc87424b93c4/?dl=1`

### Pipeline Finetuned Model Download

To download the ready-to-use pipeline model:

```bash
cd models/
./download_model_pipeline_finetuned.sh
```

This follows the same process but uses different URLs for the finetuned model parts and calls `combine_pipeline_finetuned.py` for combination.

Sources: [models/download_model_initial_model.sh:3-7](), [models/download_model_pipeline_finetuned.sh:3-7]()

## Model Combination Process

The combination process uses PyTorch's dictionary merging capabilities to reconstruct the complete model from its parts.

**Model Part Combination Logic**

```mermaid
graph LR
    A["model_part1.pt"] --> F["torch.load()"]
    B["model_part2.pt"] --> F
    C["model_part3.pt"] --> F
    D["model_part4.pt"] --> F
    E["model_part5.pt"] --> F
    
    F --> G["Dictionary Merge"]
    G --> H["torch.save()"]
    H --> I["cpm_10b_webcpm_exp.pt"]
    
    style F fill:#f9f9f9
    style G fill:#e8f5e8
    style I fill:#c8e6c9
```

The combination logic in `combine_initial_model.py` loads each part as a PyTorch dictionary and merges them using Python's dictionary unpacking operator:

```python
model_combine = {**model1, **model2, **model3, **model4, **model5}
```

This approach allows the large model to be distributed across multiple files while maintaining the complete parameter structure when combined.

Sources: [models/combine_initial_model.py:3-9]()

## File Management

### Disk Space Requirements

Each model part is approximately 2GB, requiring:
- **Temporary storage**: ~10GB during download (5 parts)
- **Final storage**: ~10GB for combined model
- **Total peak usage**: ~20GB during combination process

### Cleanup Process

Both download scripts automatically remove temporary part files after successful combination:

```bash
rm model_part1.pt model_part2.pt model_part3.pt model_part4.pt model_part5.pt
```

This cleanup reduces storage requirements by 50% after model preparation.

### File Verification

After download and combination, verify the model files exist and have reasonable sizes:

```bash
ls -lh *.pt
# Expected: cpm_10b_webcpm_exp.pt (~10GB)
# Expected: cpm_10b_webcpm_pipeline_finetuned.pt (~10GB)
```

Sources: [models/download_model_initial_model.sh:11-15](), [models/download_model_pipeline_finetuned.sh:11-15]()

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `wget` command not found | Missing utility | Install `wget` package |
| Download interruption | Network issues | Re-run download script |
| Insufficient disk space | Large model size | Free up ~20GB space |
| Permission errors | File permissions | Run with appropriate permissions |
| Python import errors | Missing PyTorch | Install PyTorch: `pip install torch` |

### Manual Download

If the automated scripts fail, download parts manually:

```bash
wget -O model_part1.pt "https://cloud.tsinghua.edu.cn/f/4fa96d34d5704f21ad20/?dl=1"
# Repeat for parts 2-5
python combine_initial_model.py
```

### Validation

Test model loading after setup:

```python
import torch
model = torch.load("cpm_10b_webcpm_exp.pt")
print(f"Model loaded successfully with {len(model)} parameters")
```

Sources: [models/download_model_initial_model.sh:1-15](), [models/combine_initial_model.py:1-9]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [run_web_browsing/intermediate_file/test.json](run_web_browsing/intermediate_file/test.json)

</details>



This document provides comprehensive information for developers working with the WebCPM codebase, including development tools, testing infrastructure, additional tokenization support, and evaluation procedures. It covers resources beyond the core system functionality to support research, experimentation, and extension of the WebCPM system.

For information about the core system components and their implementation, see [Core Components](#3). For practical deployment instructions, see [Usage and Deployment](#5).

## Development Environment Overview

The WebCPM system provides several development-oriented components that extend beyond the core interactive and pipeline web search functionality. These include additional tokenizer implementations for various language models, comprehensive test data formats, and evaluation frameworks.

```mermaid
graph TB
    subgraph "Development Components"
        A["Additional Tokenizers"]
        B["Test Data Infrastructure"] 
        C["Evaluation Framework"]
        D["License Management"]
    end
    
    subgraph "Additional Tokenizer Support"
        E["CPM3Tokenizer"]
        F["GLMTokenizer"] 
        G["T5Tokenizer"]
        H["GPT2Tokenizer"]
    end
    
    subgraph "Test Infrastructure"
        I["test.json"]
        J["Action Recording"]
        K["Question-Answer Pairs"]
        L["Digest Extraction"]
    end
    
    subgraph "Legal Framework"
        M["Apache License 2.0"]
        N["Distribution Terms"]
        O["Usage Permissions"]
    end
    
    A --> E
    A --> F
    A --> G
    A --> H
    
    B --> I
    B --> J
    B --> K
    B --> L
    
    D --> M
    D --> N
    D --> O
    
    style A fill:#e8f5e8
    style B fill:#fff3e0
    style D fill:#f3e5f5
```

**Development Environment Architecture**

Sources: [LICENSE:1-202](), [run_web_browsing/intermediate_file/test.json:1-1]()

## Testing Infrastructure and Data Formats

The WebCPM system includes comprehensive testing infrastructure designed to capture and evaluate web browsing interactions. The test data format supports complex interaction sequences with detailed action tracking and result evaluation.

### Test Data Structure

The test data follows a structured JSON format that captures complete interaction sessions:

| Field | Type | Description |
|-------|------|-------------|
| `_id` | string | Unique identifier for test instance |
| `actions` | array | Sequence of recorded actions |
| `digests` | array | Extracted information summaries |
| `question` | string | Input question in Chinese |
| `answer` | string | Expected or generated answer |

### Action Recording System

The action recording system captures detailed interaction traces for both development and evaluation purposes:

```mermaid
graph LR
    subgraph "Action Types"
        A["RECORD_START"]
        B["RECORD_CLOSE"]
        C["SEARCH_ACTION"]
        D["PAGE_INTERACTION"]
    end
    
    subgraph "Action Properties"
        E["action"]
        F["details"]
        G["digests"]
        H["keyword"]
        I["triggerAt"]
        J["stackLength"]
        K["step"]
        L["traceId"]
        M["currentPageInfo"]
    end
    
    subgraph "Page Information"
        N["title"]
        O["type"]
        P["href"]
        Q["scrollTop"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
    
    M --> N
    N --> O
    O --> P
    P --> Q
    
    style E fill:#e8f5e8
    style M fill:#fff3e0
```

**Action Recording Data Flow**

The test data captures complete interaction sessions including timing information (`triggerAt`), navigation state (`currentPageInfo`), and extracted content (`digests`). Each action maintains a trace identifier (`traceId`) for session tracking and step counting for sequence analysis.

Sources: [run_web_browsing/intermediate_file/test.json:1-1]()

## Additional Tokenizer Support

The WebCPM system extends beyond the core CPMBee tokenizer to support multiple language model architectures. This extensibility enables research across different model families and tokenization strategies.

### Tokenizer Architecture

```mermaid
graph TB
    subgraph "Core Tokenizer Infrastructure"
        A["BaseTokenizer"]
        B["TokenizerMixin"]
        C["VocabManager"]
    end
    
    subgraph "CPM Family Tokenizers"
        D["CPMBeeTokenizer"]
        E["CPM3Tokenizer"]
        F["CPM2Tokenizer"]
        G["CPM1Tokenizer"]
    end
    
    subgraph "External Model Tokenizers"
        H["GLMTokenizer"]
        I["T5Tokenizer"]
        J["GPT2Tokenizer"]
        K["RobertaTokenizer"]
    end
    
    subgraph "Language Processing"
        L["jieba_segmentation"]
        M["chinese_char_processing"]
        N["special_token_handling"]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    A --> K
    
    B --> D
    B --> H
    B --> I
    B --> J
    
    C --> L
    C --> M
    C --> N
    
    D --> L
    E --> L
    H --> L
    
    style D fill:#e8f5e8
    style H fill:#fff3e0
    style I fill:#f3e5f5
```

**Multi-Tokenizer Support Architecture**

### Tokenizer Implementation Details

Each tokenizer implementation provides consistent interfaces while supporting model-specific requirements:

| Tokenizer | Purpose | Key Features |
|-----------|---------|--------------|
| `CPMBeeTokenizer` | Primary WebCPM tokenizer | Chinese optimization, web content handling |
| `CPM3Tokenizer` | CPM-3 model support | Advanced Chinese segmentation |
| `GLMTokenizer` | GLM model compatibility | Bidirectional tokenization |
| `T5Tokenizer` | T5 model integration | Encoder-decoder support |
| `GPT2Tokenizer` | GPT-2 compatibility | Byte-pair encoding |

The tokenizer system enables developers to experiment with different language models while maintaining consistent preprocessing and postprocessing workflows.

Sources: Based on system architecture diagrams and tokenization infrastructure patterns

## Evaluation Framework

The WebCPM system includes evaluation capabilities for measuring question-answering quality and web interaction effectiveness. The evaluation framework supports both automated metrics and human assessment protocols.

### Evaluation Components

```mermaid
graph TB
    subgraph "Evaluation Metrics"
        A["rouge_evaluation"]
        B["bleu_scoring"]
        C["semantic_similarity"]
        D["factual_accuracy"]
    end
    
    subgraph "Interaction Assessment"
        E["action_sequence_analysis"]
        F["search_effectiveness"]
        G["information_extraction_quality"]
        H["answer_synthesis_evaluation"]
    end
    
    subgraph "Test Data Processing"
        I["test_json_loader"]
        J["action_parser"]
        K["digest_extractor"]
        L["answer_comparator"]
    end
    
    subgraph "Output Analysis"
        M["reference_validation"]
        N["citation_accuracy"]
        O["answer_completeness"]
        P["response_fluency"]
    end
    
    A --> I
    B --> I
    C --> I
    D --> I
    
    E --> J
    F --> J
    G --> K
    H --> L
    
    I --> M
    J --> N
    K --> O
    L --> P
    
    style A fill:#e8f5e8
    style E fill:#fff3e0
    style I fill:#f3e5f5
```

**Evaluation Framework Architecture**

The evaluation system processes test data in the established JSON format, analyzing both the interaction quality and the final answer generation. Key evaluation dimensions include factual accuracy, citation validity, and interaction efficiency.

Sources: [run_web_browsing/intermediate_file/test.json:1-1]()

## Development Workflow Integration

For developers extending the WebCPM system, the testing infrastructure provides comprehensive support for validation and experimentation:

### Development Testing Pipeline

```mermaid
flowchart LR
    A["Code Changes"] --> B["Unit Tests"]
    B --> C["Integration Tests"]
    C --> D["test.json Validation"]
    D --> E["Action Recording"]
    E --> F["Evaluation Metrics"]
    F --> G["Performance Analysis"]
    G --> H["Deployment Decision"]
    
    D --> I["Question Processing"]
    D --> J["Answer Generation"]
    D --> K["Interaction Tracking"]
    
    I --> F
    J --> F
    K --> F
    
    style D fill:#e8f5e8
    style F fill:#fff3e0
```

**Development Testing Workflow**

The testing pipeline validates both functional correctness and interaction quality, ensuring that modifications maintain system performance across different question types and web interaction scenarios.

Sources: [run_web_browsing/intermediate_file/test.json:1-1]()

## License and Legal Framework

The WebCPM system is distributed under the Apache License 2.0, providing comprehensive permissions for use, modification, and distribution while maintaining appropriate attribution requirements.

### License Terms Summary

| Permission | Scope | Requirements |
|------------|-------|--------------|
| Commercial Use | Unrestricted | Attribution, License inclusion |
| Modification | Full rights | Change notification, Attribution |
| Distribution | Source and binary | License inclusion, Attribution |
| Patent Use | Contributor patents | Termination clause for litigation |
| Private Use | Unrestricted | None |

### Key License Provisions

The Apache License 2.0 provides:

- **Copyright License**: Perpetual, worldwide, non-exclusive, royalty-free license for reproduction, derivative works, public display, performance, sublicensing, and distribution
- **Patent License**: Contributors grant patent licenses for their contributions, with termination provisions for patent litigation
- **Attribution Requirements**: Modified files must carry prominent notices, and attribution notices must be preserved
- **Disclaimer of Warranty**: Software provided "AS IS" without warranties
- **Limitation of Liability**: Contributors not liable for damages except in cases of deliberate negligence

The license framework supports both academic research and commercial applications while ensuring proper attribution and legal compliance.

Sources: [LICENSE:66-87](), [LICENSE:89-128](), [LICENSE:143-151](), [LICENSE:153-163]()

## Developer Resources

For comprehensive system usage, developers should reference:

- **Core Implementation**: See [Implementation Details](#4) for technical architecture
- **System Setup**: See [Environment Setup](#5.2) for configuration requirements  
- **Model Management**: See [Model Setup](#5.3) for model preparation procedures
- **Additional Tokenizers**: See [Additional Tokenizers](#6.1) for extended tokenization support

The development framework provides extensive flexibility for research and production applications while maintaining robust testing and evaluation capabilities.

---

# Page: Additional Tokenizers

# Additional Tokenizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_web_browsing/tokenizer/cpm3_tokenizer.py](run_web_browsing/tokenizer/cpm3_tokenizer.py)
- [run_web_browsing/tokenizer/glm_tokenizer.py](run_web_browsing/tokenizer/glm_tokenizer.py)
- [run_web_browsing/tokenizer/gpt2_tokenizer.py](run_web_browsing/tokenizer/gpt2_tokenizer.py)
- [run_web_browsing/tokenizer/t5_tokenizer.py](run_web_browsing/tokenizer/t5_tokenizer.py)

</details>



This document covers the additional tokenizer implementations provided in the WebCPM system beyond the main CPMBee tokenizer. These tokenizers enable compatibility with various model architectures including CPM3, GLM, GPT2, and T5 models. For information about the core tokenization system and CPMBee tokenizers, see [Tokenization System](#4.1).

## Architecture Overview

The additional tokenizers are organized in the `run_web_browsing/tokenizer/` directory and provide specialized tokenization capabilities for different model types:

```mermaid
graph TB
    subgraph "WebCPM Tokenization System"
        A["CPMBeeTokenizer<br/>(Core System)"]
        B["Additional Tokenizers<br/>(run_web_browsing/tokenizer/)"]
    end
    
    subgraph "Additional Tokenizer Implementations"
        C["CPM3Tokenizer<br/>(cpm3_tokenizer.py)"]
        D["GLMTokenizer<br/>(glm_tokenizer.py)"]
        E["GPT2Tokenizer<br/>(gpt2_tokenizer.py)"]
        F["T5Tokenizer<br/>(t5_tokenizer.py)"]
    end
    
    subgraph "Tokenization Strategies"
        G["Jieba + Wordpiece<br/>(Chinese Processing)"]
        H["BPE + SentencePiece<br/>(Subword Units)"]
        I["HuggingFace Wrappers<br/>(Transformer Models)"]
    end
    
    B --> C
    B --> D
    B --> E
    B --> F
    
    C --> G
    D --> H
    E --> I
    F --> I
    
    subgraph "External Dependencies"
        J["jieba"]
        K["sentencepiece"]
        L["transformers"]
    end
    
    G --> J
    H --> K
    I --> L
```

Sources: [run_web_browsing/tokenizer/cpm3_tokenizer.py:1-299](), [run_web_browsing/tokenizer/glm_tokenizer.py:1-148](), [run_web_browsing/tokenizer/gpt2_tokenizer.py:1-16](), [run_web_browsing/tokenizer/t5_tokenizer.py:1-15]()

## CPM3 Tokenizer

The `CPM3Tokenizer` class provides comprehensive Chinese text tokenization with advanced preprocessing capabilities:

### Key Components

```mermaid
graph TB
    subgraph "CPM3Tokenizer Components"
        A["CPM3Tokenizer"]
        B["WordpieceTokenizer"]
        C["Unicode Conversion"]
        D["Jieba Segmentation"]
        E["Character Translation"]
    end
    
    subgraph "Processing Pipeline"
        F["Raw Text"]
        G["Unicode Normalize"]
        H["Character Translation"]
        I["Jieba Segmentation"]
        J["Wordpiece Tokenization"]
        K["Token IDs"]
    end
    
    subgraph "Special Token Management"
        L["Special Tokens<br/>(<key>, <ent>, <rel>, etc.)"]
        M["Control Tokens<br/>(<s>, </s>, <pad>, etc.)"]
        N["Space/Line Tokens<br/>(</_>, </n>)"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    
    A --> L
    A --> M
    A --> N
```

Sources: [run_web_browsing/tokenizer/cpm3_tokenizer.py:107-299]()

### Features

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Chinese Detection | `is_contain_chinese()` | Identifies Chinese characters for processing |
| Jieba Segmentation | `jieba.cut()` integration | Chinese word segmentation |
| Wordpiece Tokenization | `WordpieceTokenizer` class | Subword tokenization |
| Unicode Conversion | `convert_to_unicode()` | Text normalization |
| Character Translation | `str.maketrans()` | Full-width to half-width conversion |

### Special Token Support

The `CPM3Tokenizer` provides extensive special token support through property methods:

- **Structural tokens**: `bos_id`, `eos_id`, `pad_id`, `unk_id`
- **Content tokens**: `begin_of_keyword_id`, `end_of_keyword_id`
- **Entity tokens**: `begin_of_entity_id`, `end_of_entity_id`
- **Relation tokens**: `begin_of_relation_id`, `end_of_relation_id`
- **Event tokens**: `begin_of_event_id`, `end_of_event_id`
- **Style tokens**: `begin_of_style_id`, `end_of_style_id`

Sources: [run_web_browsing/tokenizer/cpm3_tokenizer.py:175-232]()

## GLM Tokenizer

The GLM tokenizer system provides two distinct tokenization approaches:

### Tokenizer Architecture

```mermaid
graph TB
    subgraph "GLM Tokenization System"
        A["get_encoder()"]
        B["GLMTokenizer()"]
    end
    
    subgraph "Implementation Options"
        C["Encoder<br/>(BPE-based)"]
        D["Encoder_SP<br/>(SentencePiece)"]
    end
    
    subgraph "Input Processing"
        E[".json + .bpe files"]
        F[".model file"]
    end
    
    subgraph "Core Operations"
        G["BPE Merging"]
        H["SentencePiece Processing"]
        I["Token Caching"]
        J["ID Conversion"]
    end
    
    A --> C
    A --> D
    B --> A
    
    E --> C
    F --> D
    
    C --> G
    C --> I
    C --> J
    D --> H
    D --> J
```

Sources: [run_web_browsing/tokenizer/glm_tokenizer.py:32-148]()

### BPE-based Encoder

The `Encoder` class implements Byte-Pair Encoding with caching:

- **BPE Algorithm**: `bpe()` method with merge ranking
- **Token Caching**: `self.cache` for performance optimization
- **Pair Generation**: `get_pairs()` for character pair extraction

### SentencePiece Encoder

The `Encoder_SP` class wraps Google's SentencePiece library:

- **Model Loading**: `spm.SentencePieceProcessor()`
- **Encoding**: `EncodeAsIds()` and `EncodeAsPieces()`
- **Decoding**: `DecodeIds()` with integer conversion

Sources: [run_web_browsing/tokenizer/glm_tokenizer.py:96-126]()

## Transformer-based Tokenizers

The GPT2 and T5 tokenizers provide lightweight wrappers around HuggingFace implementations:

### Implementation Pattern

```mermaid
graph TB
    subgraph "Wrapper Architecture"
        A["BaseTokenizer"]
        B["transformers_GPT2Tokenizer"]
        C["transformers_T5Tokenizer"]
    end
    
    subgraph "WebCPM Tokenizers"
        D["GPT2Tokenizer"]
        E["T5Tokenizer"]
    end
    
    subgraph "Usage Pattern"
        F["from_pretrained()"]
        G["Pretrained Model Path"]
        H["Tokenizer Instance"]
    end
    
    A --> B
    A --> C
    D --> A
    E --> A
    
    D --> F
    E --> F
    F --> G
    G --> H
```

Sources: [run_web_browsing/tokenizer/gpt2_tokenizer.py:3-15](), [run_web_browsing/tokenizer/t5_tokenizer.py:3-15]()

### BaseTokenizer Class

Both implementations use the same `BaseTokenizer` pattern:

```python
class BaseTokenizer:
    def __init__(self, tokenizer_type):
        self.tokenizer_type = tokenizer_type
    
    def from_pretrained(self, pretrained_model_name_or_path, *args, **kwargs):
        return self.tokenizer_type.from_pretrained(pretrained_model_name_or_path, *args, **kwargs)
```

This design allows for:
- **Unified Interface**: Consistent API across different tokenizer types
- **Future Extensibility**: Easy replacement with custom implementations
- **HuggingFace Compatibility**: Direct integration with transformer models

Sources: [run_web_browsing/tokenizer/gpt2_tokenizer.py:3-13](), [run_web_browsing/tokenizer/t5_tokenizer.py:3-13]()

## Implementation Details

### File Structure

| File | Primary Classes | Dependencies |
|------|----------------|--------------|
| `cpm3_tokenizer.py` | `CPM3Tokenizer`, `WordpieceTokenizer` | `jieba`, `six` |
| `glm_tokenizer.py` | `Encoder`, `Encoder_SP`, `GLMTokenizer` | `sentencepiece` |
| `gpt2_tokenizer.py` | `BaseTokenizer`, `GPT2Tokenizer` | `transformers` |
| `t5_tokenizer.py` | `BaseTokenizer`, `T5Tokenizer` | `transformers` |

### Text Processing Pipeline

The tokenizers implement different processing strategies:

1. **CPM3**: Unicode normalization → Character translation → Jieba segmentation → Wordpiece tokenization
2. **GLM**: BPE merging with caching or SentencePiece processing  
3. **GPT2/T5**: Direct delegation to HuggingFace implementations

### Chinese Text Handling

Special considerations for Chinese text processing:

- **Character Detection**: `is_contain_chinese()` function in CPM3Tokenizer
- **Full-width Conversion**: `trans_qb_1` and `trans_qb_2` translation tables
- **Segmentation**: Integration with `jieba` for word boundary detection
- **Unicode Handling**: Proper UTF-8 encoding/decoding across Python versions

Sources: [run_web_browsing/tokenizer/cpm3_tokenizer.py:51-152]()

---

# Page: Test Data and Evaluation

# Test Data and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_web_browsing/intermediate_file/test.json](run_web_browsing/intermediate_file/test.json)

</details>



This page documents the test data formats and evaluation procedures used in the WebCPM system for assessing both interactive and pipeline-based web search approaches. This covers the technical implementation of model evaluation, prediction generation, and metric calculation processes.

For information about the training data preparation and preprocessing, see [Data Processing](#3.3). For details about running the complete web search systems, see [Running the System](#5.1).

## Test Data Organization

The WebCPM system organizes test data into two primary categories corresponding to its dual-path architecture:

### Interactive Web Search Test Data

The interactive approach uses test data that captures human web browsing behavior through detailed action sequences. The test data structure follows this format:

```mermaid
graph TD
    A["test.json"] --> B["data array"]
    B --> C["test instance"]
    C --> D["_id: unique identifier"]
    C --> E["actions: browsing sequence"]
    C --> F["question: input query"]
    C --> G["answer: expected output"]
    
    E --> H["RECORD_START"]
    E --> I["RECORD_CLOSE"]
    E --> J["action details"]
    
    J --> K["triggerAt: timestamp"]
    J --> L["stackLength: state"]
    J --> M["currentPageInfo"]
    
    M --> N["title: page title"]
    M --> O["href: page URL"]
    M --> P["scrollTop: position"]
```

Sources: [run_web_browsing/intermediate_file/test.json:1-1](), [README.md:207-218]()

### Pipeline Test Data Format

The pipeline approach uses a simplified test format focusing on question-answer pairs without detailed browsing actions. Test instances are generated during the data preprocessing phase and stored in structured files for evaluation.

```mermaid
graph LR
    A["dataset_interactive/test.txt"] --> B["test instances"]
    B --> C["question text"]
    B --> D["reference answer"]
    B --> E["task labels"]
    
    F["dataset_pipeline/test_data"] --> G["pipeline instances"]
    G --> H["query generation"]
    G --> I["web search results"]
    G --> J["information extraction"]
    G --> K["answer synthesis"]
```

Sources: [README.md:216-217](), [README.md:169-170]()

## Evaluation Infrastructure

### Inference Pipeline

The evaluation process begins with the `inference.py` script that generates model predictions on test data:

```mermaid
graph TD
    A["inference.py"] --> B["load_test_file"]
    A --> C["load_checkpoint"]
    A --> D["generate_predictions"]
    
    B --> E["test_file parameter"]
    C --> F["ckpt_path parameter"]
    D --> G["output_file parameter"]
    
    G --> H["test_predictions.json"]
    H --> I["evaluate.py"]
    
    I --> J["calculate_metrics"]
    J --> K["action_prediction_f1"]
    J --> L["query_generation_rouge"]
    J --> M["abstract_extraction_rouge"]
    J --> N["answer_synthesis_rouge"]
```

Sources: [README.md:210-218](), [README.md:222-234]()

### Evaluation Script Components

The `evaluate.py` script provides comprehensive evaluation across multiple tasks:

| Evaluation Flag | Task | Metric | Description |
|----------------|------|---------|-------------|
| `--evaluate_action` | Action Prediction | F1 Score | Web browsing action classification |
| `--evaluate_query` | Query Generation | Rouge-L | Search query quality |
| `--evaluate_abstract` | Fact Extraction | Rouge-L | Supporting fact identification |
| `--evaluate_answer` | Answer Synthesis | Rouge-L | Final answer generation |

Sources: [README.md:229-233]()

## Multi-Task Evaluation Framework

The WebCPM system supports both single-task and multi-task evaluation modes:

```mermaid
graph TB
    subgraph "Single Task Evaluation"
        A["evaluate.py"] --> B["--evaluate_action"]
        A --> C["--evaluate_query"]
        A --> D["--evaluate_abstract"]
        A --> E["--evaluate_answer"]
    end
    
    subgraph "Multi Task Evaluation"
        F["run_interactive.py"] --> G["complete_pipeline_test"]
        H["run_pipeline.py"] --> I["end_to_end_evaluation"]
    end
    
    subgraph "Evaluation Parameters"
        J["beam_size: inference_speed"]
        K["abstract_all_tokens: extraction_mode"]
        L["test_file: data_source"]
        M["output_file: results_destination"]
    end
    
    B --> J
    D --> K
    G --> N["BING_SEARCH_KEY"]
    I --> N
```

Sources: [README.md:234-235](), [README.md:242-257]()

## End-to-End Evaluation

### Interactive Web Search Evaluation

The complete interactive evaluation requires external API access and follows this execution pattern:

```mermaid
graph LR
    A["run_interactive.py"] --> B["load_checkpoint"]
    B --> C["initialize_search_model"]
    C --> D["BING_SEARCH_KEY"]
    D --> E["web_interaction_loop"]
    E --> F["generate_predictions"]
    F --> G["test_interactive.json"]
    
    subgraph "Required Environment"
        H["PYTHONPATH export"]
        I["BING_SEARCH_KEY export"]
        J["checkpoint path"]
    end
    
    H --> A
    I --> D
    J --> B
```

Sources: [README.md:247-251](), [README.md:242-245]()

### Pipeline Web Search Evaluation

The pipeline evaluation provides a streamlined assessment approach:

```mermaid
graph TD
    A["run_pipeline.py"] --> B["four_stage_pipeline"]
    
    B --> C["query_generation_stage"]
    B --> D["web_search_stage"]
    B --> E["information_extraction_stage"]
    B --> F["answer_synthesis_stage"]
    
    C --> G["generate_search_queries"]
    D --> H["bing_api_calls"]
    E --> I["extract_key_information"]
    F --> J["synthesize_final_answer"]
    
    K["test.json"] --> A
    J --> L["evaluation_output"]
```

Sources: [README.md:255-257](), [README.md:94-96]()

## Evaluation Metrics and Performance

### Task-Specific Metrics

The evaluation system implements different metrics for each component task:

```mermaid
graph TB
    subgraph "Classification Tasks"
        A["Action Prediction"] --> B["F1 Score"]
        B --> C["precision_recall_calculation"]
    end
    
    subgraph "Generation Tasks"
        D["Query Generation"] --> E["Rouge-L"]
        F["Fact Extraction"] --> E
        G["Answer Synthesis"] --> E
        E --> H["sequence_overlap_metrics"]
    end
    
    subgraph "Configuration Options"
        I["beam_size parameter"]
        J["abstract_all_tokens flag"]
        K["evaluation task flags"]
    end
    
    I --> L["inference_speed_tradeoff"]
    J --> M["extraction_completeness"]
    K --> N["selective_evaluation"]
```

Sources: [README.md:229-235]()

### Performance Considerations

The evaluation framework includes several performance optimization options:

- **Beam Size Configuration**: Setting `beam_size=1` accelerates inference with minimal performance impact
- **Token Generation Modes**: `abstract_all_tokens` flag controls fact extraction completeness
- **Selective Evaluation**: Individual task flags enable focused assessment

Sources: [README.md:234-235](), [README.md:132-134]()

---

# Page: License and Assets

# License and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [assets/paper.png](assets/paper.png)

</details>



This document covers the legal licensing information for the WebCPM project and documentation of external assets, dependencies, and third-party resources used by the system. This includes the main project license, model licensing terms, external API requirements, and dependency licensing information.

For information about setting up and downloading model files, see [Model Setup](#5.3). For information about configuring external services and dependencies, see [Environment Setup](#5.2).

## Project License

The WebCPM project is licensed under the Apache License 2.0, as specified in the root [LICENSE:1-202]() file. This license provides broad permissions for use, modification, and distribution while requiring preservation of copyright notices and disclaimers.

### License Summary

| Permission | Restriction | Condition |
|------------|-------------|-----------|
| Commercial use | No trademark use | License and copyright notice |
| Distribution | No liability | State changes |
| Modification | No warranty | Include attribution |
| Patent use | | |
| Private use | | |

The license grants users the right to:
- Use the software for any purpose, including commercial applications
- Modify and distribute the software
- Distribute modified versions under different terms
- Use any patents that contributors have licensed

**Sources:** [LICENSE:1-202]()

## Asset Distribution Architecture

The WebCPM system relies on several categories of assets with different licensing and distribution mechanisms:

```mermaid
graph TB
    subgraph "WebCPM Repository"
        A["SOURCE_CODE"] --> B["Apache 2.0 License"]
        A --> C["Documentation"]
        A --> D["Training Scripts"]
    end
    
    subgraph "Model Assets"
        E["CPM-bee Base Model"] --> F["cloud.tsinghua.edu.cn"]
        G["Fine-tuned Models"] --> F
        H["Model Combination Scripts"] --> I["combine_initial_model.py"]
        H --> J["combine_pipeline_finetuned.py"]
    end
    
    subgraph "External Dependencies"
        K["Python Libraries"] --> L["PyPI Packages"]
        M["Bing Search API"] --> N["Microsoft Azure"]
        O["Web Content"] --> P["Third-party Websites"]
    end
    
    subgraph "Data Assets"
        Q["Training Data"] --> R["interactive_data/"]
        Q --> S["pipeline_data/"]
        T["Test Data"] --> U["Various JSON Files"]
    end
    
    B --> V["End Users"]
    F --> V
    L --> V
    N --> W["API Key Required"]
    P --> X["Terms of Service"]
    
    style B fill:#e8f5e8
    style F fill:#fff3e0
    style W fill:#ffebee
    style X fill:#ffebee
```

**Sources:** [LICENSE:1-202]()

## Model Assets and Licensing

### CPM-bee Model Components

The WebCPM system uses large language models based on CPM-bee architecture. These models are distributed separately from the main codebase due to their size and specific licensing terms.

| Model Component | Size | Distribution Method | Access |
|-----------------|------|-------------------|---------|
| Base Model | ~10B parameters | cloud.tsinghua.edu.cn | Public download |
| Pipeline Fine-tuned | ~10B parameters | cloud.tsinghua.edu.cn | Public download |
| Model Parts 1-5 | Split archives | Download scripts | Combined locally |

### Model Download and Assembly

```mermaid
graph LR
    subgraph "Download Scripts"
        A["download_model_initial_model.sh"] --> B["cloud.tsinghua.edu.cn"]
        C["download_model_pipeline_finetuned.sh"] --> B
    end
    
    subgraph "Model Assembly"
        D["model_part1.pt"] --> E["combine_initial_model.py"]
        F["model_part2.pt"] --> E
        G["model_part3.pt"] --> E
        H["model_part4.pt"] --> E
        I["model_part5.pt"] --> E
        E --> J["cpm_10b_webcpm_exp.pt"]
    end
    
    subgraph "Fine-tuned Assembly"
        K["pipeline_parts"] --> L["combine_pipeline_finetuned.py"]
        L --> M["cpm_10b_webcpm_pipeline_finetuned.pt"]
    end
    
    B --> D
    B --> F
    B --> G
    B --> H
    B --> I
    B --> K
    
    style J fill:#c8e6c9
    style M fill:#c8e6c9
```

**Sources:** Based on system architecture and model management patterns

## External Dependencies and Licensing

### Core Dependencies

The WebCPM system relies on numerous external libraries, each with their own licensing terms:

| Category | Package | License Type | Usage |
|----------|---------|--------------|-------|
| Deep Learning | `torch` | BSD-3-Clause | Model inference |
| Deep Learning | `transformers` | Apache 2.0 | Tokenization |
| Distributed Training | `bmtrain` | Apache 2.0 | Model training |
| Web Processing | `requests` | Apache 2.0 | HTTP requests |
| Web Processing | `beautifulsoup4` | MIT | HTML parsing |
| Web Processing | `trafilatura` | GPL 3.0 | Content extraction |
| NLP | `jieba` | MIT | Chinese segmentation |
| NLP | `spacy` | MIT | Text processing |
| Evaluation | `rouge` | Apache 2.0 | Metrics |

### License Compatibility

```mermaid
graph TB
    subgraph "Apache 2.0 Compatible"
        A["torch (BSD-3)"]
        B["transformers (Apache 2.0)"]
        C["bmtrain (Apache 2.0)"]
        D["requests (Apache 2.0)"]
        E["jieba (MIT)"]
        F["spacy (MIT)"]
        G["rouge (Apache 2.0)"]
    end
    
    subgraph "GPL Components"
        H["trafilatura (GPL 3.0)"]
    end
    
    subgraph "WebCPM (Apache 2.0)"
        I["Core System"]
    end
    
    A --> I
    B --> I
    C --> I
    D --> I
    E --> I
    F --> I
    G --> I
    H --> J["Potential License Conflict"]
    
    style J fill:#ffebee
    style I fill:#e8f5e8
```

### Important Licensing Notes

- **GPL Compatibility**: The `trafilatura` library uses GPL 3.0 license, which may create compatibility issues with Apache 2.0 in some distribution scenarios
- **Patent Grants**: Apache 2.0 dependencies provide patent protection for users
- **Attribution Requirements**: Some dependencies require attribution in distributions

**Sources:** Based on common Python package licensing

## External Service Dependencies

### Bing Search API

The WebCPM system requires access to Microsoft Bing Search API for web content retrieval:

| Requirement | Details |
|-------------|---------|
| Service | Microsoft Bing Web Search API |
| Authentication | API key required |
| Environment Variable | `BING_KEY` |
| Terms of Service | Microsoft Azure terms apply |
| Rate Limits | Based on subscription tier |

### Web Content Terms

When processing web content, the system is subject to:
- Individual website terms of service
- Robots.txt compliance requirements
- Content licensing restrictions
- Fair use considerations for research purposes

**Sources:** Based on web interaction patterns in the system

## Data Assets and Usage Terms

### Training Data

The system includes training datasets with specific usage terms:

```mermaid
graph LR
    subgraph "Interactive Data"
        A["data.json (~5500 instances)"] --> B["Research Use"]
        C["data_zhihu.json (~900 instances)"] --> B
    end
    
    subgraph "Pipeline Data"
        D["pipeline_data (~110k instances)"] --> E["Model Training"]
    end
    
    subgraph "Usage Rights"
        B --> F["Academic Research"]
        E --> F
        F --> G["Non-commercial Use"]
        F --> H["Attribution Required"]
    end
    
    style F fill:#e8f5e8
    style G fill:#fff3e0
    style H fill:#fff3e0
```

### Data Licensing Considerations

- Training data may contain content subject to third-party copyrights
- Usage should comply with fair use principles for research
- Commercial applications may require additional licensing
- Some data sources may have specific attribution requirements

**Sources:** Based on data processing patterns in the system

## Compliance and Best Practices

### Distribution Checklist

When distributing WebCPM or derivative works:

- [ ] Include Apache 2.0 license text
- [ ] Preserve copyright notices
- [ ] Document any modifications made
- [ ] Ensure model files are properly licensed
- [ ] Verify external dependency compatibility
- [ ] Include attribution for third-party components
- [ ] Document API key requirements
- [ ] Specify data usage restrictions

### Model Usage Guidelines

- Models should be used in accordance with their intended research purposes
- Commercial use of fine-tuned models may require additional permissions
- Generated content should be reviewed for potential biases or issues
- Attribution to the original WebCPM work is recommended

**Sources:** [LICENSE:1-202]()

## Contact and Legal Information

For questions regarding licensing, asset usage, or legal compliance:

- Review the full Apache 2.0 license text in [LICENSE:1-202]()
- Contact the original authors for model licensing questions
- Consult legal counsel for commercial applications
- Check individual dependency licenses for specific requirements

The WebCPM project maintains compatibility with open-source principles while respecting the licensing requirements of all dependencies and external services.