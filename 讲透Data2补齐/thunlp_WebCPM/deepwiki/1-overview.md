<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/WebCPM · page 1 Overview · fetched 2026-11-22 -->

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

