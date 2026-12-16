<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/WebCPM · page 5 Usage and Deployment · fetched 2026-11-22 -->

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

