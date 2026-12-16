<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/WebCPM · page 3 Core Components · fetched 2026-11-22 -->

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

