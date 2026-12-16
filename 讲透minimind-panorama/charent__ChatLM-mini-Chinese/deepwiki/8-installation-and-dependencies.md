<!-- source: DeepWiki mcp.deepwiki.com · repo charent/ChatLM-mini-Chinese · page 8 Installation and Dependencies · fetched 2026-11-26 -->

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides a comprehensive guide for installing the ChatLM-mini-Chinese system and managing its dependencies. For information about using the model after installation, see [Inference and Deployment](#6).

## Overview

ChatLM-mini-Chinese is a small Chinese dialogue model with 0.2B parameters (approximately 210M when accounting for shared weights). The model can be installed and run on consumer-grade hardware with minimal GPU memory requirements.

```mermaid
flowchart TB
    subgraph "Installation Process"
        Clone["Clone Repository"] --> InstallDep["Install Dependencies"]
        InstallDep --> DownloadModel["Download Pre-trained Model"]
        DownloadModel --> Verification["Verify Installation"]
    end
    
    subgraph "Installation Options"
        Pip["pip install"] -.-> InstallDep
        Conda["conda install"] -.-> InstallDep
        HuggingFace["Hugging Face Hub"] -.-> DownloadModel
        ModelScope["ModelScope"] -.-> DownloadModel
        ManualDownload["Manual Download"] -.-> DownloadModel
    end
```

Sources: [README.md:198-235]()

## System Requirements

The system has different hardware requirements depending on your usage scenario:

| Usage | Minimum Requirements | Recommended Hardware |
|-------|---------------------|-------------|
| Inference | 512MB GPU VRAM (float16) | 4GB+ GPU VRAM |
| Pre-training | 4GB GPU VRAM (batch_size=1, fp16/bf16) | 24GB GPU VRAM |
| SFT & DPO | 8GB GPU VRAM | 16GB+ GPU VRAM |
| Hardware used in development | **Pre-training**: 2x RTX A5000 (24GB)<br>**SFT/DPO**: RTX 4060 Ti 16GB | |

Python 3.10 is strongly recommended. Older Python versions may not be compatible with the required dependencies.

Sources: [README.md:12-13](), [README.md:114-125](), [README.md:203-206]()

## Installation Steps

### 1. Clone the Repository

```bash
git clone --depth 1 https://github.com/charent/ChatLM-mini-Chinese.git
cd ChatLM-mini-Chinese
```

Sources: [README.md:198-202]()

### 2. Install Dependencies

Dependencies can be installed using either pip or conda:

```bash
# Using pip
pip install -r ./requirements.txt

# Using conda
conda install --yes --file ./requirements.txt
```

If pip installed the CPU version of PyTorch, you can install the CUDA version with:

```bash
# Install PyTorch with CUDA 11.8 support
pip3 install torch --index-url https://download.pytorch.org/whl/cu118
```

Sources: [README.md:208-216]()

### 3. Download the Pre-trained Model

You can download the model using one of the following methods:

```bash
# From Hugging Face Hub (requires Git LFS)
git clone --depth 1 https://huggingface.co/charent/ChatLM-mini-Chinese

# Alternative: From ModelScope (if Hugging Face is inaccessible)
git clone --depth 1 https://www.modelscope.cn/charent/ChatLM-mini-Chinese.git

# Move the downloaded files to the model_save directory
mv ChatLM-mini-Chinese model_save
```

You can also use ModelScope within Python code:

```python
from modelscope import snapshot_download
model_id = snapshot_download('charent/ChatLM-mini-Chinese', cache_dir='./model_save')
```

Sources: [README.md:225-237](), [README.md:151-161]()

### 4. Verify Required Files

Ensure the `model_save` directory contains the following files:

```
model_save/
├─ config.json
├─ configuration_chat_model.py
├─ generation_config.json
├─ model.safetensors
├─ modeling_chat_model.py
├─ special_tokens_map.json
├─ tokenizer.json
└─ tokenizer_config.json
```

Sources: [README.md:380-393]()

## Core Dependencies and Their Purposes

The following diagram shows the key dependencies and their relationships to system components:

```mermaid
graph TD
    subgraph "ModelComponents"
        TextToTextModel["TextToTextModel"] --> Tokenizer["PreTrainedTokenizerFast"]
        TextToTextModel --> ModelWeights["T5 Model Weights"]
        ChatBot["ChatBot Class"] --> TextToTextModel
        ChatTrainer["ChatTrainer"] --> TextToTextModel
    end
    
    subgraph "MLFrameworks"
        PyTorch["torch 2.1.1"] --> TextToTextModel
        Transformers["transformers 4.36.0"] --> TextToTextModel
        Transformers --> Tokenizer
        Accelerate["accelerate 0.25.0"] --> ChatTrainer
        PEFT["peft 0.6.2"] --> DPO["DPO Training"]
        TRL["trl 0.7.4"] --> DPO
    end
    
    subgraph "DataHandling"
        Datasets["datasets 2.15.0"] --> DataLoading["Dataset Loading"]
        PyArrow["pyarrow 14.0.1"] --> DataLoading
        FastParquet["fastparquet 2023.10.1"] --> ParquetDS["Parquet Datasets"]
        DataSketch["datasketch 1.6.4"] --> Deduplication["Dataset Deduplication"]
        Pandas["pandas 2.1.4"] --> DataProcessing["Data Processing"]
    end
    
    subgraph "TextProcessing"
        Tokenizers["tokenizers 0.15.0"] --> TokenizerTraining["Tokenizer Training"]
        SentencePiece["sentencepiece 0.1.99"] --> TokenizerTraining
        Jieba["jieba 0.42.1"] --> ChineseProcessing["Chinese Text Processing"]
        OpenCC["opencc_python_reimplemented 0.1.7"] --> ChineseProcessing
    end
    
    subgraph "Deployment"
        FastAPI["fastapi 0.109.1"] --> APIService["API Service"]
        Uvicorn["uvicorn 0.24.0.post1"] --> APIService
    end
```

Sources: [requirements.txt:1-29]()

### Dependency Categories

| Category | Key Dependencies | Purpose |
|----------|-----------------|---------|
| Core ML | torch, transformers, accelerate | Fundamental libraries for model architecture and training |
| Optimization | peft, trl | Parameter-efficient fine-tuning and reinforcement learning |
| Data Processing | datasets, pyarrow, fastparquet, pandas | Dataset loading, manipulation, and storage |
| Text Processing | tokenizers, sentencepiece, jieba | Text tokenization and Chinese-specific processing |
| Deployment | fastapi, uvicorn | Serving the model via API |
| Utilities | tqdm, rich, colorlog, fire | Progress tracking, rich formatting, logging, CLI |

Sources: [requirements.txt:1-29]()

## Dependency Installation Flow

The following diagram shows how the dependencies are installed and used in the system:

```mermaid
flowchart TB
    subgraph "Code Requirements"
        Requirements["requirements.txt"] --> PipInstall["pip install"]
        Requirements --> CondaInstall["conda install"]
    end
    
    subgraph "Core Dependencies"
        PipInstall --> PyTorch["torch 2.1.1"]
        PipInstall --> Transformers["transformers 4.36.0"]
        PipInstall --> Accelerate["accelerate 0.25.0"]
        CondaInstall --> PyTorch
        CondaInstall --> Transformers
        CondaInstall --> Accelerate
    end
    
    subgraph "Model Loading"
        PyTorch --> ModelLoading["Load Model with AutoModelForSeq2SeqLM"]
        Transformers --> ModelLoading
        ModelLoading --> RunInference["Run Inference"]
    end
    
    subgraph "Optional CUDA Support"
        NVDrivers["NVIDIA Drivers"] --> CUDA["CUDA Toolkit"]
        CUDA --> PyTorchCUDA["torch+cu118"]
        PyTorchCUDA --> GPUAcceleration["GPU Acceleration"]
    end
```

Sources: [README.md:208-216](), [README.md:154-171]()

## Verification and Testing

After installation, you can verify that everything is working correctly by running:

```bash
python cli_demo.py
```

This will load the model and start an interactive CLI session where you can chat with the model.

You can also test the API service:

```bash
python api_demo.py
```

This starts a web server that you can query using HTTP requests.

Sources: [README.md:396-399](), [README.md:401-404]()

## Troubleshooting Common Issues

### CUDA/GPU Issues

If you encounter GPU-related errors:
- Ensure NVIDIA drivers are installed and up-to-date
- Check that the CUDA version is compatible with your PyTorch version
- For memory limitations, reduce `max_seq_len` or use half-precision (`fp16`)

### Hugging Face Connection Issues

If you can't connect to Hugging Face:
- Use the ModelScope alternative as shown above
- Try a VPN or proxy if you're in a region with restricted access
- Download files manually and place them in the `model_save` directory

### Out of Memory Errors

For OOM (Out of Memory) errors during inference:
- Use half-precision with `fp16` mode
- Reduce the maximum sequence length
- Process inputs in smaller batches

Sources: [README.md:151-161](), [README.md:154-171]()

## Next Steps

After successful installation, you may want to:
- Explore the [Inference and Deployment](#6) page for usage instructions
- Learn about [Model Training](#5) if you want to fine-tune the model
- Check the [Configuration System](#3) to understand how to adjust parameters

Sources: [README.md:13](), [README.md:396-414]()

---

