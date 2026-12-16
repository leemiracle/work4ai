# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [SHA256.md](SHA256.md)
- [notebooks/gradio_web_demo.ipynb](notebooks/gradio_web_demo.ipynb)
- [pics/banner.png](pics/banner.png)
- [pics/models.png](pics/models.png)
- [pics/screencast.gif](pics/screencast.gif)

</details>



This page provides a comprehensive overview of the Chinese-LLaMA-Alpaca project, an open-source initiative to enhance Meta's LLaMA models for Chinese language processing. This document explains the project's purpose, its model family structure, system architecture, training pipeline, and deployment options. For information about model integration with specific frameworks like LangChain or llama.cpp, see [Integrations](#5).

## Project Purpose and Key Features

Chinese-LLaMA-Alpaca provides two main types of models:

1. **Chinese-LLaMA**: Base language models with expanded Chinese vocabulary and pre-training on Chinese corpora
2. **Chinese-Alpaca**: Instruction-tuned versions of Chinese-LLaMA for following commands and answering questions

Key technical features include:
- Chinese vocabulary expansion from original LLaMA tokenizer
- Multiple parameter sizes: 7B, 13B, and 33B
- Enhanced versions (Plus, Pro) trained on larger datasets
- LoRA (Low-Rank Adaptation) methodology for efficient fine-tuning
- Open-source training and inference scripts
- Support for various deployment options

Sources: [README.md:19-31](), [README_EN.md:20-31]()

## Model Family

```mermaid
flowchart TD
    LLAMA["Meta AI LLaMA\n(Original Model)"] --> ChLLAMA["Chinese-LLaMA\n(Base Version)"]
    LLAMA --> ChLLAMAPlus["Chinese-LLaMA-Plus\n(Enhanced Version)"]
    
    ChLLAMA --> ChAlpaca["Chinese-Alpaca\n(Base Version)"]
    ChLLAMAPlus --> ChAlpacaPlus["Chinese-Alpaca-Plus\n(Enhanced Version)"]
    ChLLAMAPlus --> ChAlpacaPro["Chinese-Alpaca-Pro\n(Enhanced for longer responses)"]
    
    subgraph "Model Sizes"
        Size7B["7B"]
        Size13B["13B"]
        Size33B["33B"]
    end
    
    ChLLAMA --- Size7B & Size13B & Size33B
    ChLLAMAPlus --- Size7B & Size13B & Size33B
    ChAlpaca --- Size7B & Size13B & Size33B
    ChAlpacaPlus --- Size7B & Size13B & Size33B
    ChAlpacaPro --- Size7B & Size13B & Size33B
```

The model variants have distinct characteristics and use cases:

| Model | Training Method | Vocab Size | Input Format | Best Use Cases |
|-------|----------------|------------|--------------|----------------|
| Chinese-LLaMA | CLM pre-training | 49953 | Raw text | Text continuation |
| Chinese-LLaMA-Plus | CLM pre-training (120GB data) | 49953 | Raw text | Better text continuation |
| Chinese-Alpaca | Instruction fine-tuning | 49954 (added pad token) | Templated instructions | Q&A, chat, instructions |
| Chinese-Alpaca-Plus | Instruction fine-tuning (4M data) | 49954 | Templated instructions | Better instruction following |
| Chinese-Alpaca-Pro | Optimized instruction tuning | 49954 | Templated instructions | Longer, higher quality responses |

Sources: [README.md:66-109](), [README.md:83-109](), [README_EN.md:93-108]()

## System Architecture

```mermaid
graph TD
    A["Meta LLaMA Model"] --> D
    
    subgraph "Core Components"
        D["Model Merging\n(merge_llama_with_chinese_lora.py)"]
        E["Training Scripts"]
        PT["run_clm_pt_with_peft.py\n(Pre-training)"]
        SFT["run_clm_sft_with_peft.py\n(Instruction Fine-tuning)"]
        F["Inference Systems"]
        B["Chinese-LLaMA Models"]
        C["Chinese-Alpaca Models"]
    end
    
    E --> PT & SFT
    D --> B
    D --> C
    PT --> B
    SFT --> C
    B --> F
    C --> F
    
    subgraph "Interfaces"
        G1["Transformers API\n(inference_hf.py)"]
        G2["Web UI\n(gradio_demo.py)"]
        G3["OpenAI API\n(openai_api_server.py)"]
        G4["LangChain\n(langchain/*.py)"]
    end
    
    F --> G1 & G2 & G3 & G4
    
    H["Evaluation\n(c_eval)"]
    F --> H
```

The system architecture comprises these core components:

1. **Original LLaMA**: Base model from Meta AI that serves as the foundation
2. **Model Merging**: Tools for combining LoRA weights with the base model
3. **Training Scripts**: Code for pre-training and instruction fine-tuning
4. **Chinese-LLaMA/Alpaca**: The resulting enhanced models
5. **Inference Systems**: Various methods to run the models
6. **User Interfaces**: Different ways to interact with the models
7. **Evaluation**: Benchmark testing framework for measuring performance

Sources: [README.md:19-32](), [README.md:187-199](), [README_EN.md:198-207]()

## Training Pipeline

```mermaid
flowchart TD
    subgraph "Data Preparation"
        PT_Data["Pre-training Data"]
        SFT_Data["Instruction Data\n(alpaca_data_zh_51k.json)"]
        crawl["crawl_prompt.py\n(Data Generation)"]
        merge_tok["merge_tokenizers.py\n(Vocabulary Expansion)"]
    end
    
    subgraph "Training Scripts"
        PT["run_clm_pt_with_peft.py\n(Pre-training)"]
        SFT["run_clm_sft_with_peft.py\n(Instruction Fine-tuning)"]
    end
    
    subgraph "Configuration"
        DeepSpeed["DeepSpeed Config"]
        LoRA["LoRA Parameters\n(rank, alpha, dropout)"]
    end
    
    subgraph "Training Output"
        LoRA_Weights["LoRA Weights\n(adapter_model.bin)"]
        LoRA_Config["LoRA Config\n(adapter_config.json)"]
        Tokenizer["Tokenizer Files"]
    end
    
    PT_Data --> PT
    SFT_Data --> SFT
    crawl --> SFT_Data
    merge_tok --> PT
    
    DeepSpeed --> PT
    DeepSpeed --> SFT
    LoRA --> PT
    LoRA --> SFT
    
    PT --> LoRA_Weights
    PT --> LoRA_Config
    PT --> Tokenizer
    SFT --> LoRA_Weights
    SFT --> LoRA_Config
    SFT --> Tokenizer
```

The training pipeline consists of three main stages:

1. **Vocabulary Expansion**: Extending the LLaMA tokenizer with Chinese tokens using `merge_tokenizers.py`
2. **Pre-training**: Further training on Chinese text corpus using `run_clm_pt_with_peft.py`
3. **Instruction Fine-tuning**: Training to follow instructions using `run_clm_sft_with_peft.py`

Each stage produces:
- LoRA weights (`adapter_model.bin`)
- LoRA configuration (`adapter_config.json`) 
- Tokenizer files

The process utilizes:
- DeepSpeed for distributed training
- LoRA for parameter-efficient fine-tuning
- PEFT (Parameter-Efficient Fine-Tuning) framework

Sources: [README.md:234-240](), [README_EN.md:244-250]()

## Deployment Workflow

```mermaid
flowchart TD
    Start([Start]) --> DownloadLoRA["Download LoRA Weights\n(adapter_model.bin)"]
    Start --> ObtainBase["Obtain Original LLaMA\n(pytorch_model-*.bin)"]
    
    DownloadLoRA --> Verify["Verify with SHA256\n(SHA256.md)"]
    ObtainBase --> Verify
    
    Verify --> MergeModel["Merge Model\n(merge_llama_with_chinese_lora.py)"]
    
    MergeModel --> OutputType{"Output Type"}
    OutputType -->|"HF Format"| HFOutput["Hugging Face Model\n(pytorch_model.bin)"]
    OutputType -->|"PyTorch Format"| PTHOutput["PyTorch Model\n(consolidated.*.pth)"]
    
    HFOutput --> DeployOptions
    PTHOutput --> DeployOptions
    
    subgraph "Deployment Options"
        HFInference["Transformers Inference\n(inference_hf.py)"]
        GradioUI["Gradio Web UI\n(gradio_demo.py)"]
        OpenAIAPI["OpenAI API Server\n(openai_api_server.py)"]
        LLamaCPP["llama.cpp\n(convert_llama_to_ggml.py)"]
        LangChainInt["LangChain\n(langchain/llm_chain_demo.py)"]
    end
```

To deploy and use the models:

1. **Download Components**:
   - LoRA weights from project releases
   - Original LLaMA model from Meta

2. **Verify Integrity**: Check SHA256 hashes in `SHA256.md`

3. **Merge Models**: Combine base LLaMA with Chinese LoRA weights using merge scripts

4. **Choose Deployment Method**:

   | Deployment Method | Purpose | Key Scripts |
   |-------------------|---------|-------------|
   | Transformers | Standard API usage | `inference_hf.py` |
   | Gradio Web UI | Interactive web interface | `gradio_demo.py` |
   | OpenAI API | REST API for applications | `openai_api_server.py` |
   | llama.cpp | Quantized models for efficient inference | `convert_llama_to_ggml.py` |
   | LangChain | Framework for LLM applications | `langchain/*.py` examples |

5. **Quantization Option**: For resource-constrained environments, models can be quantized to 8-bit or 4-bit precision

Sources: [README.md:168-184](), [README.md:187-199](), [README_EN.md:192-207]()

## Performance Evaluation

The models have been evaluated on various benchmarks:

1. **C-Eval**: Comprehensive Chinese evaluation dataset with 52 subjects
   - Chinese-Alpaca-Plus-33B: 44.9% (zero-shot), 43.5% (5-shot)
   - Chinese-Alpaca-Plus-13B: 41.5% (zero-shot), 39.9% (5-shot)
   - Chinese-Alpaca-Plus-7B: 36.4% (zero-shot), 32.3% (5-shot)

2. **Generation Quality**:
   - Pro models produce longer, more detailed responses
   - Plus models show improved generation quality over base versions
   - Larger models (33B > 13B > 7B) generally perform better

To evaluate models on specific tasks or benchmarks, the project provides evaluation scripts and example datasets.

Sources: [README.md:206-232](), [README_EN.md:216-240]()

## Model Sizes and Resource Requirements

The following table shows the model sizes in different precision formats:

| Model Size | FP16 (Original) | 8-bit Quantized | 4-bit Quantized |
|------------|-----------------|-----------------|-----------------|
| 7B         | 13 GB           | 7.8 GB          | 3.9 GB          |
| 13B        | 24 GB           | 14.9 GB         | 7.8 GB          |
| 33B        | 60 GB           | 32.4 GB         | 17.2 GB         |

These specifications are important to consider when planning for deployment, especially on resource-constrained environments like personal computers.

Sources: [README.md:176-183](), [README_EN.md:186-191]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [SHA256.md](SHA256.md)
- [notebooks/gradio_web_demo.ipynb](notebooks/gradio_web_demo.ipynb)
- [pics/banner.png](pics/banner.png)
- [pics/models.png](pics/models.png)
- [pics/screencast.gif](pics/screencast.gif)

</details>



This page provides an overview of the Chinese-LLaMA and Chinese-Alpaca model architectures, explaining their structure, different sizes (7B, 13B, 33B), and model variants (Base, Plus, Pro). For information about installation and setup, see [Installation and Setup](#1.2). For model usage instructions, see [Model Usage](#2).

## LLaMA Foundation Model

Chinese-LLaMA and Chinese-Alpaca are built on Meta AI's LLaMA (Large Language Model Meta AI) foundation. LLaMA is a collection of transformer-based language models that uses a standard architecture with several optimizations:

```mermaid
flowchart TD
    subgraph "LLaMA Architecture"
        input["Input Tokens"] --> emb["Token Embeddings"]
        emb --> layers["Transformer Layers"]
        layers --> ln["Final LayerNorm"]
        ln --> lm["Language Modeling Head"]
        lm --> output["Output Probabilities"]
    end

    subgraph "Transformer Layer Details"
        in["Layer Input"] --> attention["Self-Attention (RoPE)"]
        attention --> residual1["Add & Norm"]
        residual1 --> ffn["Feed-Forward Network
        (SwiGLU Activation)"]
        ffn --> residual2["Add & Norm"]
        residual2 --> out["Layer Output"]
    end
```

Sources: README.md, README_EN.md

Key LLaMA architectural features:

| Feature | Implementation |
|---------|---------------|
| Attention mechanism | Multi-head attention with Rotary Position Embeddings (RoPE) |
| Normalization | Pre-normalization using RMSNorm |
| Activation function | SwiGLU activation |
| Architecture type | Decoder-only transformer (autoregressive) |

Sources: README.md, README_EN.md

## Chinese-LLaMA Architecture

Chinese-LLaMA extends the original LLaMA model to better support Chinese language processing through two major modifications:

1. **Vocabulary Expansion**: Extending the original LLaMA tokenizer to better handle Chinese characters
2. **Continued Pre-training**: Further training on Chinese text data

```mermaid
flowchart LR
    subgraph "Chinese-LLaMA Creation Process"
        llama["Original LLaMA"] --> vocab["Vocabulary Expansion
        merge_tokenizers.py"]
        vocab --> pretrain["Chinese Pre-training
        run_clm_pt_with_peft.py"]
        pretrain --> chinese_llama["Chinese-LLaMA Model"]
    end

    subgraph "Chinese-LLaMA Variants"
        base["Base Version
        (20GB Data)"]
        plus["Plus Version
        (120GB Data)"]
    end
    
    chinese_llama --- base
    chinese_llama --- plus
```

Sources: README.md:236-239, README_EN.md:244-250

### Vocabulary Expansion

The original LLaMA model's tokenizer was expanded to support Chinese text more efficiently:

- Original LLaMA vocabulary: ~32K tokens (not optimized for Chinese)
- Chinese-LLaMA vocabulary: 49,953 tokens (added Chinese tokens)
- Implementation: Custom script for merging tokenizers ([merge_tokenizers.py]())

This expansion significantly improves encoding efficiency for Chinese text, reducing the number of tokens needed to represent Chinese characters and thus improving context utilization.

Sources: README.md:98, README_EN.md:98, README.md:237

### Pre-training Methodology

Chinese-LLaMA models were further pre-trained on Chinese corpora using LoRA (Low-Rank Adaptation):

```mermaid
flowchart TD
    subgraph "Chinese-LLaMA Pre-training"
        llama["LLaMA Base Model"] --> lora["LoRA Adapter"]
        lora --> pt["Pre-training Script
        run_clm_pt_with_peft.py"]
        pt --> weights["LoRA Weights
        adapter_model.bin"]
        
        data["Chinese Corpus"] --> pt
        config["Training Configuration
        DeepSpeed + LoRA Parameters"] --> pt
    end
```

Sources: README.md:236-239, README_EN.md:244-250

The pre-training process uses a causal language modeling (CLM) objective, where the model is trained to predict the next token given a sequence of previous tokens.

## Chinese-Alpaca Architecture

Chinese-Alpaca models are instruction-tuned versions of Chinese-LLaMA. They follow the same fundamental architecture as Chinese-LLaMA with adjustments for instruction following:

```mermaid
flowchart LR
    subgraph "Chinese-Alpaca Creation Process"
        ch_llama["Chinese-LLaMA"] --> sft["Instruction Fine-tuning
        run_clm_sft_with_peft.py"]
        sft --> ch_alpaca["Chinese-Alpaca Model"]
        
        inst_data["Instruction Data
        alpaca_data_zh_51k.json"] --> sft
    end

    subgraph "Chinese-Alpaca Variants"
        base["Base Version
        (2-3M Instructions)"]
        plus["Plus Version
        (4M Instructions)"]
        pro["Pro Version
        (4.3M Instructions,
        Optimized for longer responses)"]
    end
    
    ch_alpaca --- base
    ch_alpaca --- plus
    ch_alpaca --- pro
```

Sources: README.md:20-32, README.md:107-109, README_EN.md:20-31, README_EN.md:107-109

Key differences for Chinese-Alpaca vs Chinese-LLaMA:

- Training objective: Instruction following vs general language modeling
- Vocabulary: 49,954 tokens (added a pad token)
- Input format: Requires specific instruction template

Sources: README.md:98-99, README_EN.md:98-99

### Instruction Fine-tuning

The instruction fine-tuning process uses supervised examples in the format of instruction-response pairs:

```mermaid
flowchart TD
    subgraph "Chinese-Alpaca Training"
        ch_llama["Chinese-LLaMA"] --> lora["LoRA Adapter"]
        lora --> sft["SFT Script
        run_clm_sft_with_peft.py"]
        sft --> weights["LoRA Weights
        adapter_model.bin"]
        
        data["Instruction Data
        alpaca_data_zh_51k.json"] --> sft
        config["Training Configuration
        DeepSpeed + LoRA Parameters"] --> sft
    end
```

Sources: README.md:236-239, README_EN.md:244-250

## Model Variants and Sizes

The Chinese-LLaMA-Alpaca project provides several model variants and sizes:

```mermaid
flowchart TD
    llama["Meta AI LLaMA Model"] --> ch_llama["Chinese-LLaMA
    (Base Version)"]
    llama --> ch_llama_plus["Chinese-LLaMA-Plus
    (Enhanced Version)"]
    
    ch_llama --> ch_alpaca["Chinese-Alpaca
    (Base Version)"]
    ch_llama_plus --> ch_alpaca_plus["Chinese-Alpaca-Plus
    (Enhanced Version)"]
    ch_llama_plus --> ch_alpaca_pro["Chinese-Alpaca-Pro
    (Professional Version)"]
    
    subgraph "Model Sizes"
        size7B["7B Parameters"]
        size13B["13B Parameters"]
        size33B["33B Parameters"]
    end
    
    ch_llama --- size7B & size13B & size33B
    ch_llama_plus --- size7B & size13B & size33B
    ch_alpaca --- size7B & size13B & size33B
    ch_alpaca_plus --- size7B & size13B & size33B
    ch_alpaca_pro --- size7B & size13B & size33B
```

Sources: README.md:84-88, README_EN.md:83-85

### Model Variant Differences

| Model Variant | Training Data | Key Characteristics |
|---------------|---------------|---------------------|
| Base (LLaMA) | 20GB general Chinese data | Basic Chinese language capabilities |
| Plus (LLaMA) | 120GB general Chinese data | Enhanced Chinese language capabilities |
| Base (Alpaca) | 2-3M instruction data | Basic instruction following |
| Plus (Alpaca) | 4M instruction data | Improved instruction following |
| Pro (Alpaca) | 4.3M instruction data | Optimized for longer responses |

Sources: README.md:83-102, README_EN.md:82-101

### Model Sizes

| Parameter Size | Memory Requirements (FP16) | Quantized Size (4-bit) | Trade-offs |
|----------------|----------------------------|------------------------|------------|
| 7B | 13 GB | 3.9 GB | Fastest, least memory, lower quality |
| 13B | 24 GB | 7.8 GB | Balanced performance and quality |
| 33B | 60 GB | 17.2 GB | Highest quality, slowest, most memory |

Sources: README.md:178-184, README_EN.md:186-192

## Technical Specifications

### Tokenizer Details

The tokenizers play a crucial role in the model architecture:

| Model Type | Tokenizer Vocabulary Size | SHA256 | Notes |
|------------|---------------------------|--------|-------|
| Chinese-LLaMA | 49,953 | e2676d4ca29ca1750f6ff203328d73b189321dc5776ceede037cbd36541d70c0 | Chinese-focused vocabulary |
| Chinese-Alpaca | 49,954 | 2d967e855b1213a439df6c8ce2791f869c84b4f3b6cfacf22b86440b8192a2f8 | Adds a pad token to LLaMA vocab |

Sources: SHA256.md:46-49

### LoRA Training Details

All models use LoRA (Low-Rank Adaptation) for efficient fine-tuning:

```mermaid
flowchart TD
    subgraph "LoRA Architecture"
        input["Input"] --> base["Frozen Pre-trained Weights"]
        input --> lora_down["LoRA Down-projection"]
        lora_down --> lora_up["LoRA Up-projection"]
        lora_up --> add["Add to Main Path"]
        base --> add
        add --> output["Output"]
    end
```

LoRA parameters:
- rank: Controls capacity of adaptation
- alpha: Scaling factor
- dropout: Regularization

Sources: README.md:232-239, README_EN.md:246-250

## Model Structure Comparison

The following table summarizes the key structural differences between model types:

| Feature | Chinese-LLaMA | Chinese-Alpaca |
|---------|---------------|----------------|
| Model Type | Base language model | Instruction-tuned model |
| Training Method | Traditional CLM | Instruction fine-tuning |
| Training Data | Unsupervised general corpus | Supervised instruction data |
| Vocabulary Size | 49,953 tokens | 49,954 tokens (added pad token) |
| Input Format | Free-form text | Requires instruction template |
| Best Use Case | Text continuation | Instruction following, Q&A, chat |

Sources: README.md:93-101, README_EN.md:93-101

## Integration with Code

The model architecture integrates with several key components in the codebase:

```mermaid
flowchart TD
    subgraph "Model Weights Structure"
        orig["Original LLaMA Model"]
        lora["LoRA Weights
        adapter_model.bin"]
        merge["Model Merging
        merge_llama_with_chinese_lora.py"]
        hf["HF Format Model"]
        pth["PyTorch Format Model (.pth)"]
        
        orig --> merge
        lora --> merge
        merge --> hf
        merge --> pth
    end
    
    subgraph "Inference Components"
        hf --> trans["Transformers Inference
        inference_hf.py"]
        hf --> grad["Gradio Web UI
        gradio_demo.py"]
        hf --> api["OpenAI API Server
        openai_api_server.py"]
        pth --> cpp["llama.cpp
        Quantized Inference"]
    end
```

Sources: README.md:168-176, README_EN.md:176-184, README.md:188-200, README_EN.md:196-208

The model architecture is technically implemented through:

1. **LoRA Adapter Files**:
   - `adapter_config.json`: Configuration for the LoRA adaptation
   - `adapter_model.bin`: LoRA weights
   - `tokenizer.model`: Tokenizer file for the specific model type
   - `tokenizer_config.json`: Tokenizer configuration
   - `special_tokens_map.json`: Special tokens mapping

2. **Integration Scripts**:
   - [merge_llama_with_chinese_lora.py](): Merges base LLaMA with LoRA weights
   - [inference_hf.py](): Hugging Face Transformers inference
   - [gradio_demo.py](): Web UI using Gradio
   - [openai_api_server.py](): OpenAI-compatible API server

Sources: README.md:133-142, README_EN.md:142-151

## Conclusion

The Chinese-LLaMA and Chinese-Alpaca models maintain the core transformer-based architecture of the original LLaMA models while introducing significant improvements for Chinese language processing. The key architectural enhancements include an expanded vocabulary for efficient Chinese tokenization and specialized training on Chinese data. The different model variants (Base, Plus, Pro) and sizes (7B, 13B, 33B) offer varying trade-offs between performance, resource requirements, and capabilities.

These models are implemented as LoRA adaptations on top of the original LLaMA model, which enables efficient training and fine-tuning while allowing for easy integration with existing LLaMA deployment tools.

Sources: README.md:20-32, README_EN.md:20-31

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [SHA256.md](SHA256.md)
- [data/README.md](data/README.md)
- [notebooks/README.md](notebooks/README.md)
- [notebooks/gradio_web_demo.ipynb](notebooks/gradio_web_demo.ipynb)
- [pics/banner.png](pics/banner.png)
- [pics/models.png](pics/models.png)
- [pics/screencast.gif](pics/screencast.gif)
- [scripts/crawl_prompt.py](scripts/crawl_prompt.py)

</details>



This page provides comprehensive instructions for setting up the Chinese-LLaMA-Alpaca environment, including dependencies installation, model downloading, and preparation for inference. For detailed information about model usage after installation, please refer to [Model Usage](#2), and for training your own models, see [Training System](#3).

## Environment Requirements

Setting up Chinese-LLaMA-Alpaca requires specific hardware and software specifications to ensure optimal performance.

### Hardware Requirements

The hardware requirements depend primarily on the model size and quantization level you plan to use:

| Model Version | FP16 Size | 8-bit Quantized | 4-bit Quantized | Minimum RAM for Merging |
| :------------ | :-------: | :-------------: | :-------------: | :---------------------: |
| 7B            | 13 GB     | 7.8 GB          | 3.9 GB          | 16 GB                   |
| 13B           | 24 GB     | 14.9 GB         | 7.8 GB          | 32 GB                   |
| 33B           | 60 GB     | 32.4 GB         | 17.2 GB         | 64 GB                   |

- **For model merging**: The system requires significant RAM to load both the original LLaMA model and the LoRA weights.
- **For inference**: You can use quantized models to reduce memory requirements.
- **CPU-only usage**: Possible with quantized models (4-bit recommended).
- **GPU acceleration**: Recommended for faster inference, especially with larger models.

Sources: [README.md:176-182]()

### Software Dependencies

The following Python packages are required:

```
transformers>=4.28.0
peft>=0.3.0
accelerate>=0.20.1
bitsandbytes>=0.39.0
sentencepiece
gradio (for web demos)
```

To install dependencies:

```bash
pip install -r requirements.txt
```

For users who want to set up a web interface or use quantized models with llama.cpp, additional dependencies may be required.

Sources: [notebooks/gradio_web_demo.ipynb:75-78]()

## Installation Workflow

```mermaid
flowchart TD
    Start["Start Installation"] --> Env["Setup Python Environment"]
    Env --> Download["Download Model Files"]
    Download --> Original["Obtain Original LLaMA"]
    Download --> LoRA["Download Chinese LoRA"]
    
    Original --> Verify["Verify File Integrity\n(SHA256 Check)"]
    LoRA --> Verify
    
    Verify --> MergeChoice{"Choose Merging Method"}
    MergeChoice -->|"Online\n(Colab)"| ColabMerge["Colab Notebook Merging"]
    MergeChoice -->|"Offline\n(Local)"| ManualMerge["Manual Merging Script"]
    
    ColabMerge --> OutputFormat["Choose Output Format"]
    ManualMerge --> OutputFormat
    
    OutputFormat -->|"Hugging Face"| HFFormat["HF Format (Transformers)"]
    OutputFormat -->|"PyTorch"| PTHFormat["PyTorch .pth Format"]
    OutputFormat -->|"GGUF"| GGUFFormat["GGUF Format (llama.cpp)"]
    
    HFFormat --> InferenceSetup["Setup for Inference"]
    PTHFormat --> InferenceSetup
    GGUFFormat --> InferenceSetup
    
    InferenceSetup --> End["Installation Complete"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [README.md:68-175](), [README_EN.md:176-192]()

## Downloading Model Files

Chinese-LLaMA-Alpaca requires two components:
1. The original LLaMA base model from Meta AI
2. The Chinese LoRA weights (adapter) from this project

### Getting the Original LLaMA

Due to licensing restrictions, the original LLaMA model must be obtained directly from Meta:

1. Apply for access via [the official LLaMA repository](https://github.com/facebookresearch/llama)
2. Download the model weights after approval
3. Verify the file integrity using the SHA256 checksums (see [SHA256.md](SHA256.md))

**Note**: The original model cannot be distributed directly, so you must obtain it from the official source.

Sources: [README.md:79-81](), [README_EN.md:78-80]()

### Downloading Chinese LoRA Weights

The Chinese LoRA weights can be downloaded from several sources:

1. **Recommended models**:

| Model Name | Type | Download Links |
|------------|------|---------------|
| Chinese-LLaMA-Plus-7B | Base model | [HuggingFace](https://huggingface.co/hfl/chinese-llama-plus-lora-7b), [ModelScope](https://modelscope.cn/models/ChineseAlpacaGroup/chinese-llama-plus-lora-7b) |
| Chinese-LLaMA-Plus-13B | Base model | [HuggingFace](https://huggingface.co/hfl/chinese-llama-plus-lora-13b), [ModelScope](https://modelscope.cn/models/ChineseAlpacaGroup/chinese-llama-plus-lora-13b) |
| Chinese-Alpaca-Pro-7B | Instruction model | [HuggingFace](https://huggingface.co/hfl/chinese-alpaca-pro-lora-7b), [ModelScope](https://modelscope.cn/models/ChineseAlpacaGroup/chinese-alpaca-pro-lora-7b) |
| Chinese-Alpaca-Pro-13B | Instruction model | [HuggingFace](https://huggingface.co/hfl/chinese-alpaca-pro-lora-13b), [ModelScope](https://modelscope.cn/models/ChineseAlpacaGroup/chinese-alpaca-pro-lora-13b) |

2. **Alternative download links** are available via Baidu Pan and Google Drive (see project README)

3. After downloading, **verify checksums** using commands:
   - Linux: `sha256sum your-model-file`
   - MacOS: `shasum -a 256 your-model-file`
   - Windows: `certutil -hashfile your-model-file sha256`

Sources: [README.md:114-128](), [SHA256.md:103-121]()

### LoRA Package Contents

The downloaded LoRA package contains the following files:

```
chinese_llama_lora_7b/
  - adapter_config.json    # LoRA configuration
  - adapter_model.bin      # LoRA weights
  - special_tokens_map.json
  - tokenizer_config.json
  - tokenizer.model        # Enhanced tokenizer with Chinese vocabulary
```

Sources: [README.md:133-141](), [README_EN.md:142-151]()

## Model Merging

After obtaining both the original LLaMA model and Chinese LoRA weights, you need to merge them to create the complete model. Two methods are available:

### Online Conversion (Colab)

1. Use the provided Colab notebook for online conversion
2. Upload the required model files to Colab
3. Run the notebook to merge models
4. Download the merged model

This method is convenient for users without powerful local hardware.

Sources: [README.md:172-173](), [notebooks/README.md:11-17]()

### Manual Conversion (Local)

For local conversion, use the provided merge script:

```bash
python scripts/merge_llama_with_chinese_lora.py \
    --base_model path/to/llama/model \
    --lora_model path/to/chinese/lora \
    --output_type [huggingface|pth|gguf] \
    --output_dir path/to/output/directory
```

Key parameters:
- `--base_model`: Path to the original LLaMA model
- `--lora_model`: Path to the Chinese LoRA weights
- `--output_type`: Format of the output model (huggingface, pth, or gguf)
- `--output_dir`: Directory to save the merged model

For Alpaca-Plus or Alpaca-Pro models, follow the specific merge instructions in the wiki for multiple LoRA weight merging.

Sources: [README.md:174-175](), [README.md:130-131](), [README_EN.md:136-137]()

## Model Architecture and Integration

```mermaid
flowchart TD
    OrigLLAMA["Original LLaMA\nModel (Meta AI)"] --> VocabExp["Vocabulary\nExpansion"]
    VocabExp --> PreTrain["Chinese Pre-training"]
    
    subgraph "Chinese-LLaMA Models"
        BaseLLAMA["Chinese-LLaMA\n(Base)"]
        PlusLLAMA["Chinese-LLaMA-Plus\n(Enhanced)"]
    end
    
    PreTrain --> BaseLLAMA
    PreTrain --> PlusLLAMA
    
    BaseLLAMA --> SFT["Instruction\nFine-tuning"]
    PlusLLAMA --> SFT
    
    subgraph "Chinese-Alpaca Models"
        BaseAlpaca["Chinese-Alpaca\n(Base)"]
        PlusAlpaca["Chinese-Alpaca-Plus\n(Enhanced)"]
        ProAlpaca["Chinese-Alpaca-Pro\n(Long Response)"]
    end
    
    SFT --> BaseAlpaca
    SFT --> PlusAlpaca
    SFT --> ProAlpaca
    
    subgraph "Deployment Options"
        HFInference["Transformers\n(Python)"]
        WebUI["Gradio Web UI"]
        LlamaCPP["llama.cpp\n(Quantized)"]
        API["OpenAI API Server"]
        LangChain["LangChain\nIntegration"]
    end
    
    BaseAlpaca --> Deployment
    PlusAlpaca --> Deployment
    ProAlpaca --> Deployment
    BaseLLAMA --> Deployment
    PlusLLAMA --> Deployment
    
    Deployment --> HFInference
    Deployment --> WebUI
    Deployment --> LlamaCPP
    Deployment --> API
    Deployment --> LangChain
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [README.md:19-31](), [README_EN.md:20-31](), [README.md:83-89]()

## Model Selection Guide

When setting up your environment, choose the appropriate model based on your needs:

| Model Type | Suitable For | Input Format | Usage Scenario |
|------------|--------------|--------------|----------------|
| Chinese-LLaMA | Text completion, free-form generation | No specific template | When you need text continuation without instruction following |
| Chinese-Alpaca | Instruction following, Q&A, chat | Requires prompt template | When you need ChatGPT-like interactions with instruction following |
| Plus versions | Better Chinese understanding | Same as base versions | When you need enhanced Chinese language capabilities |
| Pro versions | Longer, more detailed responses | Same as base versions | When you need more comprehensive answers |

For most users, the Alpaca models (especially Plus or Pro versions) are recommended for general use as they provide instruction-following capabilities similar to ChatGPT.

Sources: [README.md:93-108](), [README_EN.md:93-108]()

## Post-Installation Verification

After installing and merging the models, you should verify that everything is working correctly. Here's a simple test script you can run:

```bash
# For Chinese-LLaMA models
python scripts/inference/inference_hf.py \
    --base_model path/to/merged/model \
    --interactive

# For Chinese-Alpaca models
python scripts/inference/inference_hf.py \
    --base_model path/to/merged/model \
    --with_prompt \
    --interactive
```

If the model responds appropriately, your installation is successful.

Sources: [README.md:105-106]()

## Quick Start with Web UI

To quickly test your installation with a web interface:

```bash
python scripts/inference/gradio_demo.py \
    --base_model path/to/merged/alpaca/model
```

For resource-constrained systems, add `--load_in_8bit` or `--only_cpu` options.

Sources: [notebooks/gradio_web_demo.ipynb:120-133]()

## Next Steps

After completing the installation and setup:

1. For detailed usage instructions, see [Model Usage](#2)
2. For quantization and deployment options, see [Inference Methods](#2.3)
3. For training your own models, see [Training System](#3)

Sources: [README.md:186-204](), [README_EN.md:195-213]()

---

# Page: Model Usage

# Model Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [SHA256.md](SHA256.md)
- [notebooks/gradio_web_demo.ipynb](notebooks/gradio_web_demo.ipynb)
- [pics/banner.png](pics/banner.png)
- [pics/models.png](pics/models.png)
- [pics/screencast.gif](pics/screencast.gif)

</details>



This page provides a comprehensive guide on using the Chinese-LLaMA-Alpaca models, covering the end-to-end workflow from downloading model weights to running inference. For information about training your own models, see [Training System](#3).

## Model Usage Workflow Overview

The complete workflow for using Chinese-LLaMA and Chinese-Alpaca models involves several steps, from downloading to deployment:

```mermaid
flowchart TD
    Start([Start]) --> DownloadLoRA["Download LoRA Weights"]
    Start --> ObtainLLaMA["Obtain Original LLaMA"]
    
    DownloadLoRA --> VerifyLoRA["Verify with SHA256"]
    ObtainLLaMA --> VerifyLLaMA["Verify with SHA256"]
    
    VerifyLoRA --> MergeModel["Merge Model"]
    VerifyLLaMA --> MergeModel
    
    MergeModel --> OutputFormat{"Choose Output Format"}
    OutputFormat -->|HF Format| HFOutput["Hugging Face Model"]
    OutputFormat -->|PyTorch Format| PTHOutput["PyTorch Model (.pth)"]
    
    HFOutput --> Deploy["Deploy for Inference"]
    PTHOutput --> Deploy
    
    Deploy --> DeploymentOptions{"Select Deployment Method"}
    DeploymentOptions --> Transformers["🤗 Transformers"]
    DeploymentOptions --> LLamaCPP["llama.cpp (Quantized)"]
    DeploymentOptions --> GradioUI["Gradio Web UI"]
    DeploymentOptions --> OpenAIAPI["OpenAI-compatible API"]
    DeploymentOptions --> LangChain["LangChain Integration"]
```

Sources: [README.md:62-75]()(section "内容导引"), [README.md:176-183]()(section "合并模型"), [README.md:186-200]()(section "本地推理与快速部署")

## Model Selection Guide

Before downloading, understand the differences between the available models to choose the most appropriate one for your needs.

### LLaMA vs Alpaca Models

Chinese-LLaMA and Chinese-Alpaca serve different purposes:

| Feature | Chinese-LLaMA | Chinese-Alpaca |
|---------|--------------|----------------|
| **Training method** | Traditional CLM (on general corpus) | Instruction fine-tuning |
| **Model type** | Base model | Instruction-following model (similar to ChatGPT) |
| **Training data** | Unsupervised free text | Supervised instruction data |
| **Suitable for** | Text continuation/generation | Instruction understanding (Q&A, writing, etc.) and multi-turn conversations |
| **Not suitable for** | Instruction understanding, multi-turn chat | Unrestricted free text generation |
| **Input format** | No template required | Requires specific prompt template |
| **Known issues** | May continue generating until reaching output length limit | Plus versions may give short responses (use Pro versions for longer responses) |

### Model Variants

Multiple model variants are available with different capabilities:

```mermaid
flowchart LR
    subgraph "Base Models (Chinese-LLaMA)"
        LLaMA["Base Version (20G data)"]
        LLaMAPlus["Plus Version (120G data)"]
    end
    
    subgraph "Instruction Models (Chinese-Alpaca)"
        Alpaca["Base Version (2-3M instructions)"]
        AlpacaPlus["Plus Version (4M instructions)"]
        AlpacaPro["Pro Version (4.3M instructions, optimized for longer responses)"]
    end
    
    subgraph "Parameter Sizes"
        Size7B["7B"]
        Size13B["13B"]
        Size33B["33B"]
    end
    
    LLaMA --- Size7B
    LLaMA --- Size13B
    LLaMA --- Size33B
    
    LLaMAPlus --- Size7B
    LLaMAPlus --- Size13B
    LLaMAPlus --- Size33B
    
    Alpaca --- Size7B
    Alpaca --- Size13B
    Alpaca --- Size33B
    
    AlpacaPlus --- Size7B
    AlpacaPlus --- Size13B
    AlpacaPlus --- Size33B
    
    AlpacaPro --- Size7B
    AlpacaPro --- Size13B
    AlpacaPro --- Size33B
```

### Recommended Models

For most use cases, prefer the following models:

- **For text continuation**: Chinese-LLaMA-Plus (larger training data)
- **For instruction following**: Chinese-Alpaca-Pro (better for longer responses)
- **For resource-constrained environments**: 7B models
- **For better quality with sufficient resources**: 13B or 33B models

Sources: [README.md:92-108]()(section "模型选择指引"), [README.md:114-126]()(section "推荐模型下载")

## Model Download and Verification

### Download Locations

Models can be downloaded from multiple sources:

1. Baidu Netdisk
2. Google Drive
3. Hugging Face Model Hub
4. ModelScope

### File Structure and Verification

After downloading, verify the SHA256 checksums to ensure file integrity:

```bash
# In Linux
sha256sum your-model-file

# In macOS
shasum -a 256 your-model-file

# In Windows
certutil -hashfile your-model-file sha256
```

The downloaded LoRA package contains these files (example for Chinese-LLaMA-7B):

```
chinese_llama_lora_7b/
  - adapter_config.json    # LoRA weight configuration file
  - adapter_model.bin      # LoRA weight file
  - special_tokens_map.json  # special_tokens_map file
  - tokenizer_config.json  # tokenizer configuration file
  - tokenizer.model        # tokenizer file
```

Sources: [README.md:77-109]()(section "模型下载"), [README.md:134-141]()(section on file structure), [SHA256.md:102-121]()(section "How To Check SHA256")

## Model Merging

The downloaded LoRA weights must be merged with the original LLaMA model before use.

### Merging Methods

Two approaches are available:

1. **Online Conversion**: Using Colab notebook for online merging and quantization
2. **Manual Conversion**: Offline merging to generate models in different formats

### Merged Model Sizes

| Model Size | Original (FP16) | 8-bit Quantized | 4-bit Quantized |
|------------|-----------------|-----------------|-----------------|
| 7B         | 13 GB           | 7.8 GB          | 3.9 GB          |
| 13B        | 24 GB           | 14.9 GB         | 7.8 GB          |
| 33B        | 60 GB           | 32.4 GB         | 17.2 GB         |

### Special Cases: Alpaca-Plus and Alpaca-Pro

When merging Alpaca-Plus or Alpaca-Pro models, you need both:
1. Original LLaMA weights
2. Chinese-LLaMA-Plus LoRA weights

These require a special multi-LoRA merging process detailed in the Wiki.

Sources: [README.md:167-184]()(section "合并模型"), [README.md:130-131]()(note about Alpaca Plus model merging)

## Inference Methods

### Inference Options Comparison

| Method | Platform | CPU Support | GPU Support | Quantization | UI | Key Features |
|--------|----------|-------------|-------------|--------------|----|--------------| 
| **llama.cpp** | Cross-platform | ✅ | ✅ | ✅ | ❌ | Rich quantization options, efficient local inference |
| **🤗 Transformers** | Cross-platform | ✅ | ✅ | ✅ | ✅ | Native Transformers API |
| **text-generation-webui** | Cross-platform | ✅ | ✅ | ✅ | ✅ | Web UI deployment |
| **LlamaChat** | macOS | ✅ | ❌ | ✅ | ✅ | macOS graphical interface |
| **LangChain** | Cross-platform | ✅ | ✅ | ✅ | ❌ | LLM application framework |
| **privateGPT** | Cross-platform | ✅ | ✅ | ✅ | ❌ | Multi-document Q&A framework |
| **OpenAI API Server** | Cross-platform | ✅ | ✅ | ✅ | ❌ | OpenAI API-compatible server |

```mermaid
flowchart TD
    subgraph "Models"
        BaseLLaMA["Original LLaMA"]
        MergedModel["Merged Chinese-LLaMA/Alpaca"]
        QuantModel["Quantized Models"]
    end
    
    subgraph "Inference Options"
        direction LR
        subgraph "Local Development"
            Transformers["🤗 Transformers\nPython API"]
            LangChain["LangChain\nApplication Framework"]
        end
        
        subgraph "UI Options"
            TextGenWeb["text-generation-webui\nWeb Interface"]
            GradioDemo["Gradio Demo\nLightweight UI"]
            LlamaChat["LlamaChat\nmacOS App"]
        end
        
        subgraph "Efficient Inference"
            LLamaCpp["llama.cpp\nQuantized Models"]
            APIServer["OpenAI API Server\nREST API"]
            PrivateGPT["privateGPT\nDocument Q&A"]
        end
    end
    
    BaseLLaMA --> MergedModel
    MergedModel --> QuantModel
    MergedModel --> Transformers
    MergedModel --> TextGenWeb
    MergedModel --> GradioDemo
    MergedModel --> LangChain
    MergedModel --> APIServer
    
    QuantModel --> LLamaCpp
    QuantModel --> LlamaChat
    QuantModel --> PrivateGPT
```

### Common Usage Examples

#### For Chinese-LLaMA Model:

- With **llama.cpp**: Use `-p` parameter to specify context for text continuation
- With **Transformers**: No special prompt template needed

#### For Chinese-Alpaca Model:

- With **llama.cpp**: Use `-ins` parameter to enable instruction understanding + chat mode
- With **Transformers**: Add `--with_prompt` parameter
- With **text-generation-webui**: Use `--cpu` to run without a GPU
- With **LlamaChat**: Choose "Alpaca" when loading the model
- With **Gradio Web Demo**: Simply provide the Alpaca model location

Sources: [README.md:186-202]()(section "本地推理与快速部署"), [README.md:92-109]()(section on model usage comparison)

## Example Deployment Instructions

### Hugging Face Transformers

Basic inference using the `inference_hf.py` script:

```bash
# For LLaMA models
python scripts/inference/inference_hf.py \
    --base_model path_to_merged_llama_model \
    --interactive

# For Alpaca models
python scripts/inference/inference_hf.py \
    --base_model path_to_merged_alpaca_model \
    --with_prompt \
    --interactive
```

### Gradio Web Interface

Run the Gradio web UI for interactive chat:

```bash
# Basic usage
python scripts/inference/gradio_demo.py \
    --base_model path_to_merged_alpaca_model

# With 4-bit quantization for lower memory usage
python scripts/inference/gradio_demo.py \
    --base_model path_to_merged_alpaca_model \
    --load_in_4bit
```

### Google Colab

For those without local GPU resources, use the Colab notebook:

```python
# Clone the repository
!git clone https://github.com/ymcui/Chinese-LLaMA-Alpaca.git

# Install dependencies
!pip install -r Chinese-LLaMA-Alpaca/requirements.txt
!pip install peft==0.3.0
!pip install gradio
!pip install sentencepiece

# For 8-bit quantization (if using T4 GPU in Colab)
!pip install bitsandbytes

# Launch web demo
!python Chinese-LLaMA-Alpaca/scripts/inference/gradio_demo.py \
    --base_model llama-7b-hf-transformers-4.29 \
    --lora_model chinese-alpaca-lora-7b \
    --load_in_8bit
```

Sources: [notebooks/gradio_web_demo.ipynb:121-133]()(Colab demo launch code)

## Important Notes and Limitations

1. **Memory Requirements**: Even with quantization, these models require significant RAM:
   - 7B models: ~4GB (4-bit) to ~13GB (FP16)
   - 13B models: ~8GB (4-bit) to ~24GB (FP16)
   - 33B models: ~17GB (4-bit) to ~60GB (FP16)

2. **Response Generation**:
   - Chinese-LLaMA will continue generating text until reaching output length limit if not controlled
   - Chinese-Alpaca-Plus models may give short responses (use Pro versions for longer responses)

3. **Windows-specific Issues**: On Windows, some users report issues with Chinese understanding or slow generation speed

4. **Performance Considerations**:
   - CPU inference is much slower than GPU
   - Quantization reduces memory requirements but may slightly impact model quality

5. **Known Limitations**:
   - Models may produce unpredictable or harmful content
   - Chinese understanding ability is still being improved
   - No online interactive demo is available (users must deploy locally)

Sources: [README.md:265-272]()(section "局限性"), [README.md:244-260]()(section "FAQ")

## Next Steps

- For detailed model merging instructions, see [Model Merging](#2.2)
- For specific inference methods, see [Inference Methods](#2.3)
- For evaluation of model performance, see [Evaluation](#4)
- For integration with other tools and frameworks, see [Integrations](#5)

---

# Page: Model Download

# Model Download

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [SHA256.md](SHA256.md)
- [notebooks/gradio_web_demo.ipynb](notebooks/gradio_web_demo.ipynb)
- [pics/banner.png](pics/banner.png)
- [pics/models.png](pics/models.png)
- [pics/screencast.gif](pics/screencast.gif)

</details>



This page provides instructions for downloading Chinese-LLaMA and Chinese-Alpaca model weights. Due to licensing constraints from Meta's original LLaMA model, this project releases only LoRA weights (essentially "patches") rather than complete models. These weights must be merged with the original LLaMA model to create functional Chinese language models. For merging instructions, see [Model Merging](#2.2).

## User Notice (Must Read)

Facebook's official LLaMA models prohibit commercial use, and their original weights haven't been officially open-sourced. To comply with these restrictions, this project provides only LoRA weights that must be combined with the original LLaMA model. The complete workflow involves:

1. Obtaining the original LLaMA model from Facebook or other sources
2. Downloading our Chinese LoRA weights
3. Merging them using the provided scripts
4. Verifying file integrity via SHA256 checksums

## Model Family Overview

### Model Family Relationships

```mermaid
graph TD
    LLAMA["Meta AI LLaMA\n(Original Model)"] --> ChLLAMA["Chinese-LLaMA\n(Base Version)"]
    LLAMA --> ChLLAMAPlus["Chinese-LLaMA-Plus\n(Enhanced Version)"]
    
    ChLLAMA --> ChAlpaca["Chinese-Alpaca\n(Base Version)"]
    ChLLAMAPlus --> ChAlpacaPlus["Chinese-Alpaca-Plus\n(Enhanced Version)"]
    ChLLAMAPlus --> ChAlpacaPro["Chinese-Alpaca-Pro\n(Professional Version)"]
    
    subgraph "Sizes"
        Size7B["7B"]
        Size13B["13B"]
        Size33B["33B"]
    end
    
    ChLLAMA --- Sizes
    ChLLAMAPlus --- Sizes
    ChAlpaca --- Sizes
    ChAlpacaPlus --- Sizes
    ChAlpacaPro --- Sizes
```

Sources: [README.md:84-88]()

## Model Types and Selection Guide

The project offers two main model types with different capabilities:

| Model Type | Training Method | Purpose | Best For |
|------------|----------------|---------|----------|
| Chinese-LLaMA | Traditional CLM on general corpus | Base language model | Text continuation/generation |
| Chinese-Alpaca | Instruction fine-tuning | Instruction-following model | Q&A, writing, chat |

Each type comes in different versions:

| Version | Description | Recommendation |
|---------|-------------|----------------|
| Base | Trained on 20GB Chinese data | No longer recommended for most users |
| Plus | Trained on 120GB Chinese data | Recommended for better Chinese capabilities |
| Pro | Fine-tuned for longer responses (Alpaca only) | Recommended for chat applications |

For most users, we recommend:
- **Alpaca models** for interactive applications like chatbots
- **Pro versions** for better and longer responses
- **Plus versions** if response length is not critical
- **7B or 13B** sizes for resource-constrained environments
- **33B** size for best performance when resources allow

Sources: [README.md:90-108]()

## Download and Verification Workflow

```mermaid
flowchart TD
    Start([Start]) --> DownloadLoRA["Download LoRA Weights\n(adapter_model.bin)"]
    Start --> ObtainBase["Obtain Original LLaMA\n(from Meta AI)"]
    
    DownloadLoRA --> Verify["Verify with SHA256"]
    ObtainBase --> Verify
    
    Verify --> MergeModel["Merge Model\n(merge_llama_with_chinese_lora.py)"]
    
    MergeModel --> OutputType{"Output Type"}
    OutputType -->|HF Format| HFOutput["Hugging Face Model"]
    OutputType -->|PyTorch Format| PTHOutput["PyTorch Model (.pth)"]
    
    HFOutput --> DeployOptions
    PTHOutput --> DeployOptions
    
    subgraph "Deployment Options"
        HFInference["Transformers Inference\n(inference_hf.py)"]
        GradioUI["Gradio Web UI\n(gradio_demo.py)"]
        OpenAIAPI["OpenAI-compatible API\n(openai_api_server.py)"]
        LLamaCPP["llama.cpp\n(Quantized Models)"]
        LangChainInt["LangChain Integration"]
    end
```

Sources: [README.md:63-75](), [README_EN.md:60-73]()

## Recommended Model Downloads

The following models are recommended for most users:

| Model Name | Type | Training Data | Size | Download Links |
|------------|------|--------------|------|----------------|
| Chinese-LLaMA-Plus-7B | Base model | General 120G | 790M | [Baidu](https://pan.baidu.com/s/1zvyX9FN-WSRDdrtMARxxfw?pwd=2gtr) \| [Google](https://drive.google.com/file/d/1N97m3rBj-rp-J1X8rgRfluyomEscfAq0/view?usp=sharing) \| [🤗HF](https://huggingface.co/hfl/chinese-llama-plus-lora-7b) \| [ModelScope](https://modelscope.cn/models/ChineseAlpacaGroup/chinese-llama-plus-lora-7b) |
| Chinese-LLaMA-Plus-13B | Base model | General 120G | 1.0G | [Baidu](https://pan.baidu.com/s/1VGpNlrLx5zHuNzLOcTG-xw?pwd=8cvd) \| [Google](https://drive.google.com/file/d/1q0L5Me_1j_9iiRRNfuEFUt3SOjQo3-g3/view?usp=share_link) \| [🤗HF](https://huggingface.co/hfl/chinese-llama-plus-lora-13b) \| [ModelScope](https://modelscope.cn/models/ChineseAlpacaGroup/chinese-llama-plus-lora-13b) |
| Chinese-LLaMA-Plus-33B | Base model | General 120G | 1.3G | [Baidu](https://pan.baidu.com/s/1v2WsSA0RFyVfy7FXY9A2NA?pwd=n8ws) \| [Google](https://drive.google.com/file/d/1S4pBPiIZo7fXqf8hjnFaeE7Z-yZFEta9/view?usp=share_link) \| [🤗HF](https://huggingface.co/hfl/chinese-llama-plus-lora-33b) \| [ModelScope](https://modelscope.cn/models/ChineseAlpacaGroup/chinese-llama-plus-lora-33b) |
| Chinese-Alpaca-Pro-7B | Instruction model | Instruction 4.3M | 1.1G | [Baidu](https://pan.baidu.com/s/1M7whRwG5DRRkzRXCH4aF3g?pwd=fqpd) \| [Google](https://drive.google.com/file/d/1yfIJ2IXymaTaJ8l7VMnb5LnvQFx3idh-/view?usp=share_link) \| [🤗HF](https://huggingface.co/hfl/chinese-alpaca-pro-lora-7b) \| [ModelScope](https://modelscope.cn/models/ChineseAlpacaGroup/chinese-alpaca-pro-lora-7b) |
| Chinese-Alpaca-Pro-13B | Instruction model | Instruction 4.3M | 1.3G | [Baidu](https://pan.baidu.com/s/1ok5Iiou-MovZa7bFLvt4uA?pwd=m79g) \| [Google](https://drive.google.com/file/d/1IY8PzMje1LM2bIgnniArnmmE8qYaJV_I/view?usp=share_link) \| [🤗HF](https://huggingface.co/hfl/chinese-alpaca-pro-lora-13b) \| [ModelScope](https://modelscope.cn/models/ChineseAlpacaGroup/chinese-alpaca-pro-lora-13b) |
| Chinese-Alpaca-Pro-33B | Instruction model | Instruction 4.3M | 2.1G | [Baidu](https://pan.baidu.com/s/1u2TWZcsG_PZSTnmuu7vwww?pwd=8zj8) \| [Google](https://drive.google.com/file/d/14sFEhRq9c-p8S_TiVYNBnmPr4hk-nhs-/view?usp=share_link) \| [🤗HF](https://huggingface.co/hfl/chinese-alpaca-pro-lora-33b) \| [ModelScope](https://modelscope.cn/models/ChineseAlpacaGroup/chinese-alpaca-pro-lora-33b) |

**Notes:**
1. Sizes listed are for the LoRA weights only. After merging with original LLaMA, the full models are substantially larger.
2. Alpaca-Pro models require both the original LLaMA and corresponding LLaMA-Plus model for merging.
3. Other model variants are available but no longer recommended for most users.

Sources: [README.md:117-125](), [README_EN.md:121-128]()

## Download Verification

After downloading, verify the SHA256 checksums to ensure file integrity:

**On macOS:**
```
shasum -a 256 your-model-file
```

**On Linux:**
```
sha256sum your-model-file
```

**On Windows:**
```
certutil -hashfile your-model-file sha256
```

Compare the output with the checksums listed in the SHA256.md file. This verification step is crucial to ensure you've correctly downloaded all required files.

Sources: [SHA256.md:103-121]()

## File Structure

Each downloaded package contains the following files:

```
chinese_llama_lora_7b/
  - adapter_config.json       # LoRA weight configuration file
  - adapter_model.bin         # LoRA weight file
  - special_tokens_map.json   # special_tokens_map file
  - tokenizer_config.json     # tokenizer configuration file
  - tokenizer.model           # tokenizer file 
```

### File Descriptions

- `adapter_config.json`: Configuration parameters for the LoRA adapter
- `adapter_model.bin`: The actual LoRA weights to be merged with the original LLaMA model
- `special_tokens_map.json`: Defines special tokens for the tokenizer
- `tokenizer_config.json`: Configuration for the tokenizer
- `tokenizer.model`: The extended tokenizer with enhanced Chinese vocabulary

Sources: [README.md:136-142](), [README_EN.md:144-151]()

## Using with Hugging Face Transformers

All models can be accessed directly from the Hugging Face Model Hub and used with [transformers](https://github.com/huggingface/transformers) and [PEFT](https://github.com/huggingface/peft) libraries:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

# Load the base model and tokenizer
base_model = AutoModelForCausalLM.from_pretrained("path/to/llama")
tokenizer = AutoTokenizer.from_pretrained("path/to/chinese_llama_lora_7b")

# Load the LoRA adapter
model = PeftModel.from_pretrained(base_model, "path/to/chinese_llama_lora_7b")
```

Sources: [README.md:161-165](), [README_EN.md:169-173]()

## Next Steps

After downloading the model files, you'll need to:

1. Merge the LoRA weights with the original LLaMA model (see [Model Merging](#2.2))
2. Optionally quantize the model to reduce its size (from ~13GB to ~4GB for 7B models)
3. Deploy the model using one of the supported methods (see [Inference Methods](#2.3))

Without merging, the LoRA weights cannot be used independently. The merging process creates a complete, functional model ready for inference or further fine-tuning.

Sources: [README.md:168-175](), [README_EN.md:175-182]()

---

# Page: Model Merging

# Model Merging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [SHA256.md](SHA256.md)
- [notebooks/gradio_web_demo.ipynb](notebooks/gradio_web_demo.ipynb)
- [pics/banner.png](pics/banner.png)
- [pics/models.png](pics/models.png)
- [pics/screencast.gif](pics/screencast.gif)
- [scripts/langchain/langchain_qa.py](scripts/langchain/langchain_qa.py)
- [scripts/merge_llama_with_chinese_lora.py](scripts/merge_llama_with_chinese_lora.py)
- [scripts/merge_llama_with_chinese_lora_low_mem.py](scripts/merge_llama_with_chinese_lora_low_mem.py)

</details>



This page explains how to merge LoRA weights with the original LLaMA model to create a complete Chinese-LLaMA or Chinese-Alpaca model. In the Chinese-LLaMA-Alpaca project, only LoRA weights are distributed due to licensing restrictions on the original LLaMA model. Therefore, merging is a necessary step to obtain a functioning model.

For information about downloading the LoRA weights, see [Model Download](#2.1).
For inference and deployment after merging, see [Inference Methods](#2.3).

## Merging Overview

The merging process combines:
1. **Original LLaMA weights** from Meta AI (which need to be obtained separately)
2. **LoRA weights** from the Chinese-LLaMA-Alpaca project 

To produce a complete model that can be used for inference or further fine-tuning.

```mermaid
flowchart TD
    subgraph "Model Merging Process"
        A["Original LLaMA Model"] --> |"Input"| C["merge_llama_with_chinese_lora.py"]
        B["Chinese LoRA Weights"] --> |"Input"| C
        C --> |"Output"| D["Complete Chinese-LLaMA/Alpaca Model"]
        D --> E["Hugging Face Format"]
        D --> F["PyTorch Format (.pth)"]
    end
    
    classDef model fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef output fill:#f9f9f9,stroke:#333,stroke-width:1px
    
    class A,B model
    class C process
    class D,E,F output
```

Sources: [scripts/merge_llama_with_chinese_lora.py](scripts/merge_llama_with_chinese_lora.py), [README.md:66-75](README.md:66-75)

## Merging Methods

Two merging methods are provided in the project to accommodate different user scenarios:

| Method | Use Case | Description |
|--------|----------|-------------|
| **Online Conversion** | For Google Colab users | Uses a notebook to merge models in a cloud environment |
| **Manual Conversion** | For offline use | Uses local scripts to merge models, with more control over the process |

Each method produces a complete model that can be either used directly, quantized for efficient deployment, or prepared for further fine-tuning.

Sources: [README.md:166-175](README.md:166-175)

## Model Size Considerations

When merging models, you should ensure your system has sufficient memory and disk space. The following table shows the approximate sizes for different model versions:

| Model Version | Original (FP16) | 8-bit Quantized | 4-bit Quantized |
|---------------|-----------------|-----------------|-----------------|
| 7B            | 13 GB           | 7.8 GB          | 3.9 GB          |
| 13B           | 24 GB           | 14.9 GB         | 7.8 GB          |
| 33B           | 60 GB           | 32.4 GB         | 17.2 GB         |
| 65B           | 120 GB          | ~60 GB          | 38.5 GB         |

Sources: [README.md:176-182](README.md:176-182)

## Merging Process Technical Details

The merging process involves several key steps implemented in the script:

```mermaid
flowchart TB
    subgraph "Technical Merging Process"
        A["Load Base LLaMA Model"] --> B["Load LoRA Model(s)"]
        B --> C["Check Vocabulary Size Compatibility"]
        C --> D["Resize Token Embeddings"]
        D --> E["Merge Weights (LoRA A & B matrices)"]
        E --> F["Save in Selected Format"]
        
        F --> G["Hugging Face Format"]
        F --> H["PyTorch Format"]
        
        H --> I["Single Shard (7B)"]
        H --> J["Multiple Shards (13B+)"]
    end
    
    classDef step fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef output fill:#f9f9f9,stroke:#333,stroke-width:1px
    
    class A,B,C,D,E,F step
    class G,H,I,J output
```

Sources: [scripts/merge_llama_with_chinese_lora.py:214-349](scripts/merge_llama_with_chinese_lora.py:214-349)

### Key Technical Components

1. **Model Loading**: 
   - Loads the base LLaMA model using Hugging Face's `LlamaForCausalLM`
   - Supports regular loading or offloading for low-memory machines

2. **Vocabulary Expansion**:
   - Ensures the model's vocabulary is expanded to include Chinese tokens
   - Verifies that tokenizer and model vocabulary sizes match

3. **Weight Merging**:
   - For each LoRA adapter:
     - Non-LoRA weights are directly copied
     - LoRA weights are merged using the formula: `original_weight += (lora_B @ lora_A) * scaling`
   - The LoRA scaling factor is calculated as `lora_alpha / lora_r`

4. **Output Formats**:
   - **Hugging Face format**: Compatible with transformers library
   - **PyTorch format**: `.pth` files suitable for deployment frameworks like llama.cpp

5. **Sharding for Large Models**:
   - 7B models: single file
   - 13B models: 2 shards
   - 33B models: 4 shards
   - 65B models: 8 shards

Sources: [scripts/merge_llama_with_chinese_lora.py:77-117](scripts/merge_llama_with_chinese_lora.py:77-117), [scripts/merge_llama_with_chinese_lora.py:222-288](scripts/merge_llama_with_chinese_lora.py:222-288)

## Using the Merging Scripts

### Primary Merging Script

The main script for merging is `merge_llama_with_chinese_lora.py`. It can be run as follows:

```bash
python merge_llama_with_chinese_lora.py \
    --base_model path/to/llama/model \
    --lora_model path/to/first/lora/model[,path/to/second/lora/model] \
    --output_type [pth|huggingface] \
    --output_dir path/to/output/dir
```

Sources: [scripts/merge_llama_with_chinese_lora.py:1-8](scripts/merge_llama_with_chinese_lora.py:1-8)

### Low Memory Variant

For systems with limited memory, an alternative script is provided:

```bash
python merge_llama_with_chinese_lora_low_mem.py \
    --base_model path/to/llama/model \
    --lora_model path/to/first/lora[,path/to/second/lora] \
    --output_type [pth|huggingface] \
    --output_dir path/to/output/dir
```

The low memory variant:
- Processes model weights in chunks
- Uses efficient memory management
- May be slower but works on systems with limited RAM

Sources: [scripts/merge_llama_with_chinese_lora_low_mem.py:1-8](scripts/merge_llama_with_chinese_lora_low_mem.py:1-8), [scripts/merge_llama_with_chinese_lora_low_mem.py:226-345](scripts/merge_llama_with_chinese_lora_low_mem.py:226-345)

### Script Arguments

| Argument | Description | Required |
|----------|-------------|----------|
| `--base_model` | Path to the base LLaMA model | Yes |
| `--lora_model` | Path(s) to LoRA model(s), comma-separated for multiple | Yes |
| `--output_type` | Format of output model: `pth` or `huggingface` | No (default: `pth`) |
| `--output_dir` | Directory to save the merged model | No (default: `./`) |
| `--offload_dir` | Temporary folder for offloading (useful for low-RAM machines) | No (main script only) |
| `--verbose` | Show detailed messages | No (low memory script only) |

Sources: [scripts/merge_llama_with_chinese_lora.py:19-28](scripts/merge_llama_with_chinese_lora.py:19-28), [scripts/merge_llama_with_chinese_lora_low_mem.py:19-30](scripts/merge_llama_with_chinese_lora_low_mem.py:19-30)

## Multiple LoRA Merging

For some model variants (like Chinese-Alpaca-Plus), you need to merge multiple LoRA weights:

```mermaid
flowchart LR
    A["Original LLaMA"] --> D
    B["Chinese-LLaMA-Plus LoRA"] --> D
    C["Chinese-Alpaca-Plus LoRA"] --> D
    D["merge_llama_with_chinese_lora.py"] --> E["Complete Chinese-Alpaca-Plus"]
    
    classDef model fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef output fill:#f9f9f9,stroke:#333,stroke-width:1px
    
    class A,B,C model
    class D process
    class E output
```

To merge multiple LoRA weights, provide them as a comma-separated list:

```bash
python merge_llama_with_chinese_lora.py \
    --base_model path/to/llama-7b \
    --lora_model path/to/chinese-llama-plus-lora-7b,path/to/chinese-alpaca-plus-lora-7b \
    --output_type huggingface \
    --output_dir path/to/chinese-alpaca-plus-7b
```

Sources: [scripts/merge_llama_with_chinese_lora.py:255-268](scripts/merge_llama_with_chinese_lora.py:255-268), [scripts/merge_llama_with_chinese_lora_low_mem.py:239-262](scripts/merge_llama_with_chinese_lora_low_mem.py:239-262)

## Verifying Merged Models

After merging, you should verify the SHA256 checksums of the merged model files to ensure correctness:

1. Use appropriate command for your OS:
   ```bash
   # macOS
   shasum -a 256 your-model-file
   
   # Linux
   sha256sum your-model-file
   
   # Windows
   certutil -hashfile your-model-file sha256
   ```

2. Compare the output with the checksums in `SHA256.md`

Sources: [SHA256.md:75-121](SHA256.md:75-121)

## Common Issues and Troubleshooting

### Vocabulary Size Mismatch

If you encounter an error about vocabulary size mismatch, you likely used an incompatible combination of tokenizer and LoRA weights:

```
The vocab size of the tokenizer does not match the vocab size of the LoRA weight.
Did you misuse the LLaMA tokenizer with the Alpaca-LoRA weight?
```

**Solution**: Ensure you use:
- LLaMA tokenizer with LLaMA-LoRA weights
- Alpaca tokenizer with Alpaca-LoRA weights

This issue occurs because Alpaca models have one additional token (pad token) compared to LLaMA models.

Sources: [scripts/merge_llama_with_chinese_lora.py:281-287](scripts/merge_llama_with_chinese_lora.py:281-287), [scripts/merge_llama_with_chinese_lora_low_mem.py:246-252](scripts/merge_llama_with_chinese_lora_low_mem.py:246-252)

### Memory Issues

If you encounter out-of-memory errors:

1. Use the low-memory script: `merge_llama_with_chinese_lora_low_mem.py`
2. For the main script, try using the `--offload_dir` option to specify a temporary folder for offloading

Sources: [scripts/merge_llama_with_chinese_lora.py:226-237](scripts/merge_llama_with_chinese_lora.py:226-237)

### SHA256 Mismatch

If SHA256 values don't match after merging:
- PyTorch version may affect metadata (but not weights)
- Recommend using PyTorch ≥ 1.13.0 for consistency with published SHA256 values

Sources: [SHA256.md:76-80](SHA256.md:76-80)

## After Merging: Next Steps

After successful merging, your model can be:

1. **Used for inference** with frameworks like:
   - 🤗 transformers
   - llama.cpp
   - text-generation-webui
   
2. **Quantized** to reduce size and memory requirements

3. **Fine-tuned** further on specific tasks

For these next steps, please refer to [Inference Methods](#2.3).

Sources: [README.md:186-200](README.md:186-200)

---

# Page: Inference Methods

# Inference Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [SHA256.md](SHA256.md)
- [notebooks/gradio_web_demo.ipynb](notebooks/gradio_web_demo.ipynb)
- [pics/banner.png](pics/banner.png)
- [pics/models.png](pics/models.png)
- [pics/screencast.gif](pics/screencast.gif)
- [scripts/inference/inference_hf.py](scripts/inference/inference_hf.py)

</details>



This page provides an overview of the different methods for running inference with Chinese-LLaMA and Chinese-Alpaca models. It covers deployment options, usage parameters, and selection guidance to help you choose the most appropriate inference method for your needs.

For model downloading instructions, see [Model Download](#2.1). For merging LoRA weights with base models, see [Model Merging](#2.2).

## Overview of Available Inference Methods

The Chinese-LLaMA-Alpaca project supports multiple inference and deployment methods, each with different features and requirements.

### Inference Methods Architecture

```mermaid
graph TD
    Models["Model Options"] --> InferMethods["Inference Methods"]
    
    Models --> BaseLLaMA["LLaMA Base Model"]
    Models --> MergedLLaMA["Chinese-LLaMA/Alpaca (Merged)"]
    Models --> QuantModel["Quantized Model (GGML Format)"]
    
    InferMethods --> HF["inference_hf.py\nHuggingFace Transformers"]
    InferMethods --> Gradio["gradio_demo.py\nGradio Web UI"]
    InferMethods --> API["openai_api_server.py\nOpenAI API"]
    InferMethods --> OtherMethods["Other Methods"]
    
    OtherMethods --> LlamaCpp["llama.cpp\nQuantized Inference"]
    OtherMethods --> WebUI["text-generation-webui\nAdvanced Web UI"]
    OtherMethods --> LChat["LlamaChat\n(macOS)"]
    OtherMethods --> LChain["LangChain Integration"]
    OtherMethods --> PGPT["privateGPT\nDocument QA"]
```

Sources: [README.md:186-196](), [README_EN.md:188-207]()

### Comparison of Inference Methods

The following table summarizes the features and requirements of each inference method:

| Method | Features | Platform | CPU | GPU | Quantization | UI |
| :--- | --- | :---: | :---: | :---: | :---: | :---: |
| **inference_hf.py** | Native transformers API | General | ✅ | ✅ | ✅ | ❌ |
| **gradio_demo.py** | Interactive chat interface | General | ✅ | ✅ | ✅ | ✅ |
| **openai_api_server.py** | OpenAI-compatible API | General | ✅ | ✅ | ✅ | ❌ |
| **llama.cpp** | Efficient quantization | General | ✅ | ✅ | ✅ | ❌ |
| **text-generation-webui** | Advanced web UI | General | ✅ | ✅ | ✅ | ✅ |
| **LlamaChat** | macOS GUI | macOS | ✅ | ❌ | ✅ | ✅ |
| **LangChain** | LLM application framework | General | ✅ | ✅ | ✅ | ❌ |
| **privateGPT** | Document QA framework | General | ✅ | ✅ | ✅ | ❌ |

Sources: [README.md:190-197](), [README_EN.md:192-207]()

## Model Selection for Inference

Before running inference, it's important to understand the differences between Chinese LLaMA and Chinese Alpaca models to select the appropriate one for your use case:

| Aspect | Chinese LLaMA | Chinese Alpaca |
| --- | --- | --- |
| Model Type | Base model | Instruction-tuned model |
| Training Method | Traditional CLM | Instruction fine-tuning |
| Use Case | Text continuation | Q&A, writing, chat |
| Input Format | Raw text | Requires instruction template |
| Multi-turn Support | Limited | Yes (with appropriate handling) |
| Command Line Flag | No special flag needed | `--with_prompt` in inference_hf.py |
| llama.cpp Usage | Use `-p` for context | Use `-ins` for instruction mode |
| LlamaChat Setting | Select "LLaMA" | Select "Alpaca" |

Sources: [README.md:93-108](), [README_EN.md:93-108]()

## Inference Pipeline

The inference process follows a similar flow across different methods:

```mermaid
sequenceDiagram
    participant User
    participant Script as "inference_hf.py"
    participant Tokenizer as "LlamaTokenizer"
    participant Model as "LlamaForCausalLM"
    participant Generate as "model.generate"
    
    User->>Script: "Input Text"
    
    alt Alpaca Model (with_prompt=True)
        Script->>Script: "generate_prompt(input)"
    end
    
    Script->>Tokenizer: "tokenizer(input_text)"
    Tokenizer->>Script: "inputs (input_ids, attention_mask)"
    
    Script->>Generate: "model.generate(inputs, generation_config)"
    Generate->>Script: "generation_output"
    
    Script->>Tokenizer: "tokenizer.decode(output)"
    Tokenizer->>Script: "decoded_text"
    
    alt Alpaca Model (with_prompt=True)
        Script->>Script: "Extract response after '### Response:'"
    end
    
    Script->>User: "Final Output"
```

Sources: [scripts/inference/inference_hf.py:56-170]()

## Generation Parameters

All inference methods use similar generation parameters to control text generation quality:

```mermaid
graph TD
    GenConfig["generation_config (inference_hf.py)"]
    
    GenConfig --> Temp["temperature: 0.2"]
    GenConfig --> TopK["top_k: 40"]
    GenConfig --> TopP["top_p: 0.9"]
    GenConfig --> Sample["do_sample: True"]
    GenConfig --> Beams["num_beams: 1"]
    GenConfig --> RepPen["repetition_penalty: 1.1"]
    GenConfig --> MaxTok["max_new_tokens: 400"]
```

Sources: [scripts/inference/inference_hf.py:28-36]()

These parameters can be adjusted to control the style and quality of the generated text:

- `temperature`: Controls randomness (higher = more random)
- `top_k`: Limits to top K tokens for sampling
- `top_p`: Nucleus sampling probability threshold
- `do_sample`: Whether to use sampling (vs. greedy decoding)
- `num_beams`: Number of beams for beam search
- `repetition_penalty`: Penalizes repetition
- `max_new_tokens`: Maximum new tokens to generate

## Prompt Templates for Alpaca Models

When using Alpaca models, inputs need to be wrapped in a specific template. The `inference_hf.py` script applies this automatically when the `--with_prompt` flag is used:

```
Below is an instruction that describes a task.
Write a response that appropriately completes the request.

### Instruction:

{instruction}

### Response:

```

This template is slightly different from the one used during training but has been found to give better results. Other inference methods like llama.cpp and LlamaChat automatically apply the appropriate template when in instruction/Alpaca mode.

Sources: [scripts/inference/inference_hf.py:42-46]()

## Transformers Inference (inference_hf.py)

The `inference_hf.py` script provides a straightforward way to run inference using the Hugging Face Transformers library.

### Usage

```bash
python scripts/inference/inference_hf.py \
    --base_model /path/to/merged/model \
    --tokenizer_path /path/to/tokenizer \
    --with_prompt  # Add this flag for Alpaca models
```

### Key Parameters

- `--base_model`: Path to the merged model
- `--lora_model`: Path to the LoRA model (optional)
- `--tokenizer_path`: Path to the tokenizer
- `--with_prompt`: Flag to use instruction template (for Alpaca models)
- `--interactive`: Run in interactive mode
- `--data_file`: Input file for batch inference
- `--predictions_file`: Output file for predictions
- `--gpus`: GPU IDs to use
- `--only_cpu`: Use only CPU for inference
- `--load_in_8bit`: Load the model in 8-bit mode

Sources: [scripts/inference/inference_hf.py:3-14]()

### Examples

```bash
# Interactive mode with Chinese LLaMA
python scripts/inference/inference_hf.py --base_model chinese-llama-7b --interactive

# Interactive mode with Chinese Alpaca
python scripts/inference/inference_hf.py --base_model chinese-alpaca-7b --with_prompt --interactive

# Batch inference with input file
python scripts/inference/inference_hf.py --base_model chinese-alpaca-7b --with_prompt \
    --data_file input.txt --predictions_file output.json
```

Sources: [scripts/inference/inference_hf.py:104-170]()

## Gradio Web Interface (gradio_demo.py)

For a more user-friendly experience, the Gradio web interface provides an interactive chat UI for communicating with the models.

### Usage

```bash
python scripts/inference/gradio_demo.py \
    --base_model /path/to/merged/model \
    --lora_model /path/to/lora/model
```

### Key Parameters

- `--base_model`: Path to the base model
- `--lora_model`: Path to the LoRA model (optional)
- `--gpus`: GPU IDs to use
- `--only_cpu`: Use only CPU for inference
- `--load_in_8bit`: Load the model in 8-bit mode (recommended for T4 GPUs)

Sources: [notebooks/gradio_web_demo.ipynb:125-133]()

### Colab Demo

You can also run the Gradio demo in Google Colab using the provided notebook: `notebooks/gradio_web_demo.ipynb`.

Sources: [notebooks/gradio_web_demo.ipynb]()

## OpenAI API Server (openai_api_server.py)

For applications designed to work with the OpenAI API, you can run a compatible API server with Chinese LLaMA or Alpaca models.

### Usage

```bash
python scripts/inference/openai_api_server.py \
    --base_model /path/to/merged/model
```

This runs a server that implements a subset of the OpenAI API, allowing you to use your models with applications built for OpenAI models.

Sources: [README.md:199](), [README_EN.md:207]()

## Other Inference Methods

Besides the three main methods described above, several other deployment options are available:

- **llama.cpp**: Efficient C++ implementation with quantization support
  - Optimized for CPU inference and memory-constrained environments
  - Use `-p` flag for LLaMA models and `-ins` flag for Alpaca models

- **text-generation-webui**: Feature-rich web UI with various plugins
  - Comprehensive interface with advanced features
  - Supports model switching, parameter tuning, and more

- **LlamaChat**: Native macOS GUI application
  - Simple interface specifically for macOS users
  - Select "LLaMA" or "Alpaca" when loading the model

- **LangChain**: Framework for building applications with LLMs
  - Useful for integrating models into larger applications
  - Example code available in the `scripts/langchain` directory

- **privateGPT**: Framework for question-answering over documents
  - Built on LangChain
  - Enables document querying with the model

Sources: [README.md:190-197](), [README_EN.md:192-207]()

## Choosing the Right Method

| Use Case | Recommended Method |
| --- | --- |
| Quick testing and scripting | inference_hf.py |
| Interactive chat UI | gradio_demo.py |
| Integration with applications | openai_api_server.py |
| Low-resource deployment | llama.cpp (quantized) |
| Document QA | privateGPT or LangChain |
| macOS users | LlamaChat |

Sources: [README.md:190-197](), [README_EN.md:192-207]()

---

# Page: Transformers Inference

# Transformers Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [SHA256.md](SHA256.md)
- [notebooks/gradio_web_demo.ipynb](notebooks/gradio_web_demo.ipynb)
- [pics/banner.png](pics/banner.png)
- [pics/models.png](pics/models.png)
- [pics/screencast.gif](pics/screencast.gif)
- [scripts/inference/inference_hf.py](scripts/inference/inference_hf.py)

</details>



This page provides a comprehensive guide on using Hugging Face's Transformers library for running inference with Chinese-LLaMA and Chinese-Alpaca models. It covers model loading, configuration options, and both interactive and batch inference modes. For other inference methods, see [Inference Methods](#2.3) or for web interface options, see [Gradio Web Interface](#2.3.2).

## Overview

Transformers inference provides a straightforward way to interact with Chinese-LLaMA and Chinese-Alpaca models using the Hugging Face Transformers library. The project includes a dedicated Python script (`inference_hf.py`) that handles model loading, text generation, and output processing.

### Key Features

- Support for both base LLaMA and LoRA-augmented models
- Interactive mode for conversational interactions
- Batch inference for processing multiple inputs
- CPU and GPU support with optional 8-bit quantization
- Memory-efficient attention mechanism
- Configurable generation parameters

Sources: [scripts/inference/inference_hf.py](), [README.md:161-164]()

## Inference Workflow

```mermaid
flowchart TD
    subgraph "Input Processing"
        A["User Input"] --> B["Add Prompt Template\n(if --with_prompt)"]
        B --> C["Tokenize Input"]
    end

    subgraph "Model Loading"
        D["Load Base Model\n(LlamaForCausalLM)"] --> E["Load Tokenizer"]
        E --> F["Check Vocab Size"]
        F --> G{"Load LoRA?"}
        G -->|"Yes"| H["Load LoRA Weights\n(PeftModel)"]
        G -->|"No"| I["Use Base Model"]
        H --> J["Final Model"]
        I --> J
    end

    subgraph "Text Generation"
        J --> K["Generate Text\nwith Parameters"]
        K --> L["Decode Output"]
        L --> M["Extract Response\n(if --with_prompt)"]
    end

    C --> K
    M --> N["Final Response"]
```

Sources: [scripts/inference/inference_hf.py:55-75](), [scripts/inference/inference_hf.py:102-170]()

## Model Setup and Loading

Before running inference, you need to:

1. Download the base LLaMA model
2. Download the Chinese-LLaMA or Chinese-Alpaca LoRA weights
3. Optionally merge the models (or use LoRA directly)

The script loads the model components as follows:

```mermaid
flowchart LR
    A["Base LLaMA Model"] --> D["LlamaForCausalLM"]
    B["Chinese LoRA\nWeights"] --> E["PeftModel"]
    C["Tokenizer"] --> F["LlamaTokenizer"]
    
    D --> G["Check & Resize\nVocabulary"]
    F --> G
    G --> H{"LoRA Model\nProvided?"}
    
    H -->|"Yes"| I["Merged Model\nwith LoRA"]
    H -->|"No"| J["Base Model\nOnly"]
    E --> I
```

Sources: [scripts/inference/inference_hf.py:66-88]()

### Model Loading Options

| Option | Description | Default |
|--------|-------------|---------|
| `--base_model` | Path to the base LLaMA model (required) | None |
| `--lora_model` | Path to the LoRA model weights | None |
| `--tokenizer_path` | Path to the tokenizer | Same as lora_model or base_model |
| `--load_in_8bit` | Load model in 8-bit quantization | False |
| `--only_cpu` | Force CPU-only inference | False |
| `--gpus` | Comma-separated list of GPUs to use | "0" |

Sources: [scripts/inference/inference_hf.py:3-14]()

## Inference Modes

The script supports two inference modes:

### 1. Interactive Mode

Interactive mode provides a command-line interface for real-time conversation with the model.

Usage:
```bash
python scripts/inference/inference_hf.py --base_model [path] --lora_model [path] --interactive --with_prompt
```

This mode:
- Takes user input from the console
- Processes input through the model
- Displays the model's response
- Supports continuous interaction until empty input is provided

> **Note**: This mode only supports single-turn question answering and does not maintain conversation history. For multi-turn dialogue, use llama.cpp or LlamaChat.

Sources: [scripts/inference/inference_hf.py:104-138]()

### 2. Batch Inference Mode

Batch mode processes multiple inputs provided in a text file, with one instruction per line.

Usage:
```bash
python scripts/inference/inference_hf.py --base_model [path] --lora_model [path] --data_file [input_file] --predictions_file [output_file] --with_prompt
```

This mode:
- Reads inputs from the specified file
- Processes each input through the model
- Saves all results to a JSON file
- Also saves the generation configuration used

Sources: [scripts/inference/inference_hf.py:139-172]()

## Text Generation Configuration

The script uses the following default generation parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| temperature | 0.2 | Controls randomness (lower = more deterministic) |
| top_k | 40 | Limits vocabulary to top k tokens at each step |
| top_p | 0.9 | Nucleus sampling probability threshold |
| do_sample | True | Enable sampling-based generation |
| num_beams | 1 | Number of beams for beam search (1 = no beam search) |
| repetition_penalty | 1.1 | Penalty for repeating tokens |
| max_new_tokens | 400 | Maximum length of generated text |

These parameters balance quality and creativity in responses. You can modify these values in the script if needed.

Sources: [scripts/inference/inference_hf.py:28-36]()

## Prompt Templates

When using the `--with_prompt` flag, inputs are wrapped in a template to guide the model:

```
Below is an instruction that describes a task.
Write a response that appropriately completes the request.

### Instruction:

{instruction}

### Response:

```

This template is particularly important for Chinese-Alpaca models, which are instruction-tuned. The template format slightly differs from the one used during training but produces better results.

Sources: [scripts/inference/inference_hf.py:42-46](), [scripts/inference/inference_hf.py:50-53]()

## Advanced Options

### Memory-Efficient Attention

The script applies a memory-efficient attention patch by default, which reduces memory consumption during inference. This is particularly helpful for running larger models.

```python
apply_attention_patch(use_memory_efficient_attention=True)
```

### NTK Scaling

The script supports NTK (Neural Tangent Kernel) scaling, which can be controlled via the `--alpha` parameter:

```bash
python scripts/inference/inference_hf.py --base_model [path] --alpha auto
```

Valid values for alpha include "auto" or a specific float value (default is "1.0").

Sources: [scripts/inference/inference_hf.py:24-26]()

## Model Selection Guide

It's important to select the appropriate model type and enable the right parameters. Use this table to guide your selection:

| Model Type | With Prompt | Example Use Case |
|------------|-------------|------------------|
| Chinese-LLaMA | No | Text continuation, creative writing |
| Chinese-Alpaca | Yes | Instruction following, Q&A |
| Chinese-Alpaca-Pro | Yes | Longer, more detailed responses |

For Chinese-Alpaca models, always use the `--with_prompt` flag to enable instruction-following capabilities.

Sources: [README.md:93-108]()

## Memory Requirements

Consider these approximate memory requirements when choosing a model:

| Model Size | Original (FP16) | 8-bit Quantized | 4-bit Quantized |
|------------|-----------------|-----------------|-----------------|
| 7B         | 13 GB           | 7.8 GB          | 3.9 GB          |
| 13B        | 24 GB           | 14.9 GB         | 7.8 GB          |
| 33B        | 60 GB           | 32.4 GB         | 17.2 GB         |

For machines with limited memory, consider:
1. Using 8-bit quantization (`--load_in_8bit`)
2. Running on CPU (`--only_cpu`)
3. Using a smaller model size

Sources: [README.md:178-182]()

## Example Usage

### Basic interactive mode with Chinese-Alpaca:

```bash
python scripts/inference/inference_hf.py \
  --base_model path/to/llama-7b \
  --lora_model path/to/chinese-alpaca-lora-7b \
  --with_prompt \
  --interactive
```

### Batch inference with Chinese-LLaMA:

```bash
python scripts/inference/inference_hf.py \
  --base_model path/to/llama-7b \
  --lora_model path/to/chinese-llama-lora-7b \
  --data_file input_prompts.txt \
  --predictions_file results.json
```

### Low-memory setup:

```bash
python scripts/inference/inference_hf.py \
  --base_model path/to/llama-7b \
  --lora_model path/to/chinese-alpaca-lora-7b \
  --with_prompt \
  --interactive \
  --load_in_8bit \
  --only_cpu
```

## Integration with Hugging Face Code

For programmatic usage in your Python code, you can use the Hugging Face Transformers library directly:

```python
from transformers import LlamaForCausalLM, LlamaTokenizer
from peft import PeftModel

# Load base model
base_model = LlamaForCausalLM.from_pretrained(
    "path/to/llama-7b",
    torch_dtype=torch.float16,
    device_map="auto"
)

# Load tokenizer
tokenizer = LlamaTokenizer.from_pretrained("path/to/chinese-alpaca-lora-7b")

# Resize embedding if needed
if base_model.get_input_embeddings().weight.size(0) != len(tokenizer):
    base_model.resize_token_embeddings(len(tokenizer))

# Load LoRA weights
model = PeftModel.from_pretrained(
    base_model,
    "path/to/chinese-alpaca-lora-7b",
    torch_dtype=torch.float16,
    device_map="auto"
)

# Generate text
inputs = tokenizer("你好，请介绍一下自己。", return_tensors="pt")
outputs = model.generate(inputs["input_ids"], max_new_tokens=200)
print(tokenizer.decode(outputs[0], skip_special_tokens=True))
```

Sources: [scripts/inference/inference_hf.py:66-88](), [scripts/inference/inference_hf.py:124-136]()

## Troubleshooting

### Model Cannot Understand Chinese
Ensure you're using the correct model and tokenizer. The tokenizer from the Chinese-LLaMA or Chinese-Alpaca model is required, not the original LLaMA tokenizer.

### Poor Quality Responses
- For Chinese-Alpaca models, ensure you're using the `--with_prompt` flag
- Consider adjusting generation parameters like temperature or top_p
- The Pro series models generally produce higher quality and longer responses

### Memory Issues
- Use `--load_in_8bit` to reduce memory usage
- Try running with `--only_cpu` if GPU memory is insufficient
- Consider using a smaller model (7B instead of 13B or 33B)

Sources: [README.md:245-271]()

---

# Page: Gradio Web Interface

# Gradio Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [SHA256.md](SHA256.md)
- [data/README.md](data/README.md)
- [notebooks/README.md](notebooks/README.md)
- [notebooks/gradio_web_demo.ipynb](notebooks/gradio_web_demo.ipynb)
- [pics/banner.png](pics/banner.png)
- [pics/models.png](pics/models.png)
- [pics/screencast.gif](pics/screencast.gif)
- [scripts/crawl_prompt.py](scripts/crawl_prompt.py)
- [scripts/inference/gradio_demo.py](scripts/inference/gradio_demo.py)

</details>



This document covers the Gradio web interface implementation for Chinese-LLaMA-Alpaca models. The interface provides an interactive web-based chat experience for engaging with the Chinese Alpaca instruction-tuned models. For information about other inference methods, see [Transformers Inference](#2.3.1) or [OpenAI API Server](#2.3.3).

## Overview

The Gradio web interface creates a user-friendly chat interface that allows users to interact with Chinese Alpaca models directly in their browser. It provides real-time streaming responses and customizable generation parameters while requiring minimal setup.

```mermaid
flowchart TD
    subgraph "User Interface"
        UI["Gradio Web UI"]
        Params["Generation Parameters"]
        Chat["Chat History"]
    end
    
    subgraph "Model Backend"
        TokenProcess["Tokenizer"]
        ModelInf["LLaMA Model Inference"]
        StreamGen["Streaming Generation"]
    end
    
    User("User") --> UI
    UI --> TokenProcess
    Params --> ModelInf
    TokenProcess --> ModelInf
    ModelInf --> StreamGen
    StreamGen --> Chat
    Chat --> User
    
    class User person
```

Sources: [scripts/inference/gradio_demo.py:288-378]()

## Installation and Setup

### Prerequisites

- Python 3.8+
- PyTorch
- Transformers library
- PEFT library
- Gradio
- A merged model (see [Model Merging](#2.2))

### Setup Instructions

1. Install required dependencies:
```bash
pip install -r requirements.txt
pip install peft==0.3.0
pip install gradio
pip install sentencepiece
```

2. Run the web interface script with a path to your base model and LoRA weights:
```bash
python scripts/inference/gradio_demo.py --base_model /path/to/base_model --lora_model /path/to/lora_model
```

Sources: [scripts/inference/gradio_demo.py:16-54](), [notebooks/gradio_web_demo.ipynb:74-78](), [notebooks/gradio_web_demo.ipynb:131-133]()

## Usage and Configuration

### Command-line Arguments

The web interface supports various configuration options:

| Argument | Description | Default |
|----------|-------------|---------|
| `--base_model` | Path to the base model (required) | None |
| `--lora_model` | Path to the LoRA model | None |
| `--tokenizer_path` | Path to the tokenizer | Auto-detected |
| `--gpus` | GPU devices to use | "0" |
| `--share` | Share Gradio domain name | True |
| `--port` | Port for the Gradio demo | 19324 |
| `--max_memory` | Maximum input prompt length | 256 |
| `--load_in_8bit` | Use 8-bit quantization | False |
| `--only_cpu` | Use only CPU for inference | False |
| `--alpha` | Scaling factor for NTK method | "1.0" |

Sources: [scripts/inference/gradio_demo.py:16-54]()

### User Interface Components

The interface consists of the following elements:

1. **Chat Area**: Displays conversation history
2. **Input Text Box**: For entering user messages
3. **Submit Button**: Sends the message
4. **Clear History Button**: Resets the conversation
5. **Generation Parameters**:
   - Maximum New Token Length: Controls response length
   - Top P: Controls diversity via nucleus sampling
   - Temperature: Controls randomness
   - Top K: Limits vocabulary for next token selection
   - Do Sample: Enables random sampling
   - Repetition Penalty: Reduces repetition in generated text

```mermaid
flowchart TB
    subgraph "Gradio Interface Components"
        Chat["Chat History Display"]
        Input["User Input Text Area"]
        Submit["Submit Button"]
        Clear["Clear History Button"]
        
        subgraph "Generation Parameters"
            MaxToken["Maximum New Token Length"]
            TopP["Top P Value"]
            Temp["Temperature"]
            TopK["Top K Value"]
            Sample["Do Sample Checkbox"]
            RepPen["Repetition Penalty"]
        end
    end
    
    User("User") --> Input
    Input --> Submit
    Submit --> ModelProcess("Model Processing")
    ModelProcess --> Chat
    Clear --> ResetChat("Reset Chat History")
    
    MaxToken --> ModelProcess
    TopP --> ModelProcess
    Temp --> ModelProcess
    TopK --> ModelProcess
    Sample --> ModelProcess
    RepPen --> ModelProcess
    
    Chat --> User
    
    class User person
```

Sources: [scripts/inference/gradio_demo.py:289-335]()

## Technical Implementation

### System Architecture

The Gradio web interface integrates with the Chinese-LLaMA-Alpaca models through a series of components that handle model loading, text generation, and user interaction.

```mermaid
flowchart TD
    subgraph "Gradio Demo Application"
        Setup["setup()"] 
        UserFn["user()"]
        Predict["predict()"]
        ResetInput["reset_user_input()"]
        ResetState["reset_state()"]
        GenPrompt["generate_prompt()"]
    end
    
    subgraph "Model Management"
        ModelLoad["LlamaForCausalLM.from_pretrained()"]
        TokenizerLoad["LlamaTokenizer.from_pretrained()"]
        PeftLoad["PeftModel.from_pretrained()"]
        CacheClearing["clear_torch_cache()"]
    end
    
    subgraph "Generation System"
        Stream["Stream (StoppingCriteria)"]
        Iterator["Iteratorize"]
        ModelGen["model.generate()"]
    end
    
    Setup --> ModelLoad
    Setup --> TokenizerLoad
    Setup --> PeftLoad
    
    UserFn --> Predict
    Predict --> GenPrompt
    Predict --> ModelGen
    ModelGen --> Stream
    Stream --> Iterator
    
    ResetInput --> UserFn
    ResetState --> UserFn
    
    CacheClearing --> ModelGen
    
    Iterator --"token stream"--> ChatUI["Gradio Chat UI"]
```

Sources: [scripts/inference/gradio_demo.py:73-121](), [scripts/inference/gradio_demo.py:147-212](), [scripts/inference/gradio_demo.py:221-281]()

### Key Components

1. **Model Initialization (`setup`)**:
   - Loads the base model and tokenizer
   - Applies LoRA weights if specified
   - Handles vocabulary resizing if needed
   - Sets up device mapping (CPU/GPU)

2. **User Interaction (`user`, `reset_user_input`, `reset_state`)**:
   - Manages user inputs and chatbot state
   - Formats input for the model

3. **Prompt Generation (`generate_prompt`)**:
   - Creates the final prompt by combining instruction and user input

4. **Text Generation (`predict`)**:
   - Manages generation parameters
   - Calls the model for text generation
   - Handles output processing

5. **Streaming Mechanism (`Stream`, `Iteratorize`)**:
   - Enables real-time token streaming to the UI
   - Implements custom stopping criteria for generation

Sources: [scripts/inference/gradio_demo.py:73-121](), [scripts/inference/gradio_demo.py:124-144](), [scripts/inference/gradio_demo.py:147-212](), [scripts/inference/gradio_demo.py:221-281]()

## Generation Process Flow

The following diagram illustrates the complete flow of text generation in the Gradio web interface:

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio UI"
    participant UserFn as "user() Function"
    participant PredictFn as "predict() Function"
    participant ModelGen as "model.generate()"
    participant Streaming as "Streaming System"
    
    User->>GradioUI: Input message
    GradioUI->>UserFn: Process input
    UserFn->>GradioUI: Update UI (show user message)
    UserFn->>PredictFn: Submit for generation
    
    PredictFn->>PredictFn: Format prompt
    PredictFn->>PredictFn: Set generation parameters
    PredictFn->>ModelGen: Request text generation
    
    ModelGen->>Streaming: Generate with callback
    
    loop For each token
        Streaming->>PredictFn: Yield next token
        PredictFn->>GradioUI: Update response in real-time
        GradioUI->>User: Display partial response
    end
    
    PredictFn->>GradioUI: Complete generation
    GradioUI->>User: Show final response
```

Sources: [scripts/inference/gradio_demo.py:221-281](), [scripts/inference/gradio_demo.py:347-373]()

## Running in Google Colab

For users without local GPU resources, the Gradio interface can be run in Google Colab. The project provides a notebook (`notebooks/gradio_web_demo.ipynb`) that:

1. Clones the repository
2. Installs required dependencies
3. Downloads model weights from Hugging Face
4. Launches the Gradio interface with appropriate parameters

This allows users to experience the Chinese-LLaMA-Alpaca models without local hardware requirements.

Sources: [notebooks/gradio_web_demo.ipynb]()

## Troubleshooting

### Common Issues

1. **Out of Memory Errors**:
   - Try using `--load_in_8bit` for quantization
   - Reduce model size (e.g., use 7B instead of 13B)
   - Add `--only_cpu` flag (slower but requires less VRAM)

2. **Model Loading Errors**:
   - Ensure you're using the correct paths for base model and LoRA weights
   - Verify SHA256 checksums of downloaded model files (see [SHA256.md]())

3. **Poor Generation Quality**:
   - Ensure you're using the Alpaca model (not base LLaMA) for instruction following
   - Adjust generation parameters (temperature, top_p, etc.)
   - For better responses, consider using Pro version models which are optimized for longer outputs

Sources: [README.md:106-108](), [README.md:192-199](), [SHA256.md]()

## Integration with Other Components

The Gradio web interface is one part of the larger Chinese-LLaMA-Alpaca ecosystem, specifically designed for interactive chat-based use of the instruction-tuned Alpaca models.

```mermaid
flowchart TD
    subgraph "Inference Methods"
        GradioWeb["Gradio Web Interface"]
        TransInf["Transformers Inference"]
        OpenAIAPI["OpenAI API Server"]
        LlamaCPP["llama.cpp"]
        WebUI["text-generation-webui"]
        LC["LangChain Integration"]
    end
    
    subgraph "Model Types"
        LLaMA["Chinese-LLaMA\n(Base Models)"]
        Alpaca["Chinese-Alpaca\n(Instruction Models)"]
    end
    
    subgraph "Deployment Options"
        CPUDeploy["CPU Deployment"]
        GPUDeploy["GPU Deployment"]
        Quantized["Quantized Models"]
    end
    
    Alpaca --> GradioWeb
    LLaMA -.-> |"Not optimal for"| GradioWeb
    
    CPUDeploy --> GradioWeb
    GPUDeploy --> GradioWeb
    Quantized --> GradioWeb
    
    GradioWeb --- TransInf
    GradioWeb --- OpenAIAPI
    GradioWeb --- LlamaCPP
    GradioWeb --- WebUI
    GradioWeb --- LC
```

Sources: [README.md:96-108](), [README.md:186-208]()

The Gradio web interface is specifically optimized for interaction with Chinese Alpaca models, providing a chat-like experience similar to ChatGPT. It's not recommended for use with base LLaMA models, which are better suited for text continuation rather than instruction following.

---

# Page: OpenAI API Server

# OpenAI API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SHA256.md](SHA256.md)
- [pics/screencast.gif](pics/screencast.gif)
- [scripts/langchain/langchain_sum.py](scripts/langchain/langchain_sum.py)
- [scripts/merge_tokenizer/merge_tokenizers.py](scripts/merge_tokenizer/merge_tokenizers.py)
- [scripts/openai_server_demo/README.md](scripts/openai_server_demo/README.md)
- [scripts/openai_server_demo/openai_api_protocol.py](scripts/openai_server_demo/openai_api_protocol.py)
- [scripts/openai_server_demo/openai_api_server.py](scripts/openai_server_demo/openai_api_server.py)

</details>



The OpenAI API Server provides a simple way to deploy Chinese-LLaMA and Chinese-Alpaca models with an interface that mimics the OpenAI API format. This allows developers to use familiar API patterns while leveraging the Chinese language capabilities of these models. The server supports text completions, chat completions, and text embeddings, making it easy to build applications on top of Chinese-LLaMA-Alpaca models.

For information about running inference with other methods like Transformers or Gradio Web Interface, see [Inference Methods](#2.3) and their respective subsections.

## Overview

The OpenAI API Server is a FastAPI-based server that loads Chinese-LLaMA or Chinese-Alpaca models and exposes them through endpoints compatible with the OpenAI API format. This enables seamless integration with existing applications designed for OpenAI's API, with minimal adjustments needed to work with Chinese-LLaMA-Alpaca models.

```mermaid
flowchart TD
    Client["Client Application"] --> API["OpenAI API Server"]
    API --> Model["Chinese-LLaMA/Alpaca Model"]
    
    subgraph "API Endpoints"
        Completions["/v1/completions"]
        ChatCompletions["/v1/chat/completions"]
        Embeddings["/v1/embeddings"]
    end
    
    API --> Completions
    API --> ChatCompletions
    API --> Embeddings
```

Sources: [scripts/openai_server_demo/openai_api_server.py:172-222](), [scripts/openai_server_demo/README.md:1-9]()

## Installation and Setup

Before running the API server, you need to install the required dependencies:

```bash
pip install fastapi uvicorn shortuuid
```

Sources: [scripts/openai_server_demo/README.md:9-12]()

## Server Configuration

The server is configured through command-line arguments. Here are the key parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--base_model` | Path to the HF format model weights and configuration | Required |
| `--lora_model` | Path to Chinese-Alpaca LoRA weights directory | Optional |
| `--tokenizer_path` | Path to the tokenizer directory | Same as `lora_model` or `base_model` |
| `--gpus` | GPU device IDs to use | "0" |
| `--only_cpu` | Use only CPU for inference | False |
| `--load_in_8bit` | Load model in 8-bit precision | False |
| `--alpha` | Scaling factor for NTK method | "1.0" |

The server loads models differently based on the provided parameters:
- If only `base_model` is provided, it loads a merged/standalone model
- If both `base_model` and `lora_model` are provided, it loads the base model and applies the LoRA weights

Sources: [scripts/openai_server_demo/openai_api_server.py:6-19](), [scripts/openai_server_demo/README.md:19-32]()

## Model Loading Architecture

The server loads the model into memory at startup, supporting both complete models and models with LoRA adapters. Here's how the model loading works:

```mermaid
flowchart TD
    Start["Server Start"] --> LoadTokenizer["Load Tokenizer"]
    LoadTokenizer --> LoadBaseModel["Load Base Model"]
    LoadBaseModel --> CheckVocabSize{"Vocab Size\nMatch?"}
    CheckVocabSize -->|No| ResizeEmbeddings["Resize Model Embeddings"]
    CheckVocabSize -->|Yes| CheckLoRA{"LoRA Model\nProvided?"}
    ResizeEmbeddings --> CheckLoRA
    CheckLoRA -->|Yes| LoadLoRA["Load LoRA Weights"] 
    CheckLoRA -->|No| UseBaseModel["Use Base Model"]
    LoadLoRA --> MoveToDevice["Move to Device"]
    UseBaseModel --> MoveToDevice
    MoveToDevice --> ServerReady["Server Ready"]
```

Sources: [scripts/openai_server_demo/openai_api_server.py:46-77]()

## API Endpoints

The server provides three main endpoints that mimic the OpenAI API:

### 1. Text Completions (`/v1/completions`)

This endpoint generates text completions based on a given prompt. It wraps the prompt in an instruction template suitable for Alpaca models.

#### Request Format:
```json
{
  "prompt": "Tell me about Beijing",
  "max_tokens": 128,
  "temperature": 0.7,
  "top_p": 0.75,
  "top_k": 40,
  "num_beams": 4,
  "repetition_penalty": 1.0,
  "do_sample": true
}
```

#### Response Format:
```json
{
  "id": "cmpl-3watqWsbmYgbWXupsSik7s",
  "object": "text_completion",
  "created": 1686067311,
  "model": "chinese-llama-alpaca",
  "choices": [
    {
      "index": 0,
      "text": "Beijing is the capital of China."
    }
  ]
}
```

Sources: [scripts/openai_server_demo/openai_api_server.py:196-210](), [scripts/openai_server_demo/README.md:35-107]()

### 2. Chat Completions (`/v1/chat/completions`)

This endpoint provides a chat interface with support for multiple conversation turns. It's particularly suitable for Chinese-Alpaca models that are instruction-tuned.

#### Request Format:
```json
{
  "messages": [
    {"role": "user", "message": "Tell me about Hangzhou"},
    {"role": "assistant", "message": "Hangzhou is a beautiful city. What would you like to know?"},
    {"role": "user", "message": "Tell me about West Lake"}
  ],
  "max_tokens": 128,
  "temperature": 0.7
}
```

#### Response Format:
```json
{
  "id": "chatcmpl-5L99pYoW2ov5ra44Ghwupt",
  "object": "chat.completion",
  "created": 1686143170,
  "model": "chinese-llama-alpaca",
  "choices": [
    {"index": 0, "message": {"role": "user", "content": "Tell me about Hangzhou"}},
    {"index": 1, "message": {"role": "assistant", "content": "Hangzhou is a beautiful city. What would you like to know?"}},
    {"index": 2, "message": {"role": "user", "content": "Tell me about West Lake"}},
    {"index": 3, "message": {"role": "assistant", "content": "West Lake is a famous scenic spot in Hangzhou, known as 'paradise on earth'."}}
  ]
}
```

Sources: [scripts/openai_server_demo/openai_api_server.py:174-194](), [scripts/openai_server_demo/README.md:125-227]()

### 3. Text Embeddings (`/v1/embeddings`)

This endpoint generates vector representations (embeddings) for text inputs, which can be used for semantic search, text classification, and other NLP tasks.

#### Request Format:
```json
{
  "input": "今天天气真不错"
}
```

#### Response Format:
```json
{
  "object": "list",
  "data": [
    {
      "object": "embedding",
      "embedding": [0.003643923671916127, -0.0072653163224458694, ...],
      "index": 0
    }
  ],
  "model": "chinese-llama-alpaca"
}
```

Sources: [scripts/openai_server_demo/openai_api_server.py:212-221](), [scripts/openai_server_demo/README.md:247-284]()

## Internal Architecture

The server uses several internal functions to handle different types of requests. Here's how they are connected to the API endpoints:

```mermaid
flowchart TD
    ChatEndpoint["/v1/chat/completions"] --> GenerateChatPrompt["generate_chat_prompt()"]
    CompletionEndpoint["/v1/completions"] --> GenerateCompletionPrompt["generate_completion_prompt()"]
    
    GenerateChatPrompt --> Predict["predict()"]
    GenerateCompletionPrompt --> Predict
    
    EmbeddingEndpoint["/v1/embeddings"] --> GetEmbedding["get_embedding()"]
    
    Predict --> Tokenizer["tokenizer()"]
    Predict --> ModelGenerate["model.generate()"]
    
    GetEmbedding --> ModelForward["model()"]
    
    ModelGenerate --> Decode["tokenizer.decode()"]
    ModelForward --> NormalizeEmbedding["F.normalize()"]
```

Sources: [scripts/openai_server_demo/openai_api_server.py:79-170]()

## Request Processing Flow

The following diagram illustrates the processing flow for a request, from receiving it to returning the response:

```mermaid
sequenceDiagram
    participant Client
    participant APIServer as "OpenAI API Server"
    participant Preprocessor as "Request Preprocessor"
    participant Model as "LLaMA/Alpaca Model"
    participant Postprocessor as "Response Postprocessor"
    
    Client->>APIServer: Send API Request
    APIServer->>Preprocessor: Process Request
    
    alt is Chat Request
        Preprocessor->>Preprocessor: Format with generate_chat_prompt()
    else is Completion Request
        Preprocessor->>Preprocessor: Format with generate_completion_prompt()
    else is Embedding Request
        Preprocessor->>Model: Direct to get_embedding()
    end
    
    Preprocessor->>Model: Send to predict()
    Model->>Model: Generate Text
    Model->>Postprocessor: Raw Output
    Postprocessor->>Postprocessor: Format Response
    Postprocessor->>APIServer: Formatted Response
    APIServer->>Client: Return API Response
```

Sources: [scripts/openai_server_demo/openai_api_server.py:105-170]()

## Advanced Parameters

The API server supports several advanced parameters for controlling the text generation process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `max_tokens` | Maximum number of tokens to generate | 128 |
| `temperature` | Controls randomness (0.0-2.0) | 0.7 (chat), 0.1 (completion) |
| `top_p` | Nucleus sampling parameter | 0.75 |
| `top_k` | Top-k sampling parameter | 40 |
| `num_beams` | Number of beams for beam search | 4 |
| `repetition_penalty` | Penalty for repeating tokens | 1.0 |
| `do_sample` | Whether to use sampling | True |

These parameters allow fine control over the generation process to suit different application needs:
- Lower `temperature` values (e.g., 0.2) result in more deterministic outputs
- Higher values (e.g., 0.8) produce more diverse and creative responses
- `top_p` and `top_k` control the token selection strategy during random sampling
- `num_beams` controls beam search width (num_beams=1 is greedy decoding)
- `repetition_penalty` helps prevent the model from repeating itself

Sources: [scripts/openai_server_demo/openai_api_server.py:105-144](), [scripts/openai_server_demo/README.md:106-119](), [scripts/openai_server_demo/README.md:229-246]()

## Running the Server

To start the server, use the following command:

```bash
python scripts/openai_server_demo/openai_api_server.py --base_model /path/to/base_model --lora_model /path/to/lora_model --gpus 0,1
```

The server will start on port 19327 and listen on all interfaces (0.0.0.0).

Sources: [scripts/openai_server_demo/openai_api_server.py:224-228](), [scripts/openai_server_demo/README.md:14-17]()

## Best Practices for Model Selection

For optimal performance with the API server, consider the following guidelines:

1. For chat-based applications:
   - Use Chinese-Alpaca models (preferably Pro or Plus variants)
   - These models are instruction-tuned and better suited for dialogue

2. For text completion:
   - Either Chinese-LLaMA or Chinese-Alpaca models can be used
   - Chinese-LLaMA is more suitable for open-ended text generation

3. For embeddings:
   - Any model variant can generate embeddings
   - Embedding dimensions correspond to model size (e.g., 7B models produce 4096-dimensional vectors)

4. Resource considerations:
   - For limited GPU memory, use 8-bit quantization with `--load_in_8bit`
   - For CPU-only deployment, use `--only_cpu`

Sources: [scripts/openai_server_demo/README.md:35-107](), [README.md:90-109]()

## Integration Examples

The OpenAI API Server can be used with various clients that support the OpenAI API format. Here's a simple example using `curl`:

```bash
curl http://localhost:19327/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{   
    "messages": [
      {"role": "user", "message": "Tell me about Chinese history"}
    ],
    "max_tokens": 150,
    "temperature": 0.7
  }'
```

For more complex applications, the server can be integrated with frameworks like LangChain that support the OpenAI API format.

Sources: [scripts/openai_server_demo/README.md:133-142](), [README.md:195-201]()

## Troubleshooting

If you encounter issues with the API server, here are some common problems and solutions:

1. Model loading errors:
   - Verify the SHA256 checksums of model files
   - Ensure model paths are correct and accessible

2. Out of memory errors:
   - Try enabling 8-bit quantization with `--load_in_8bit`
   - Reduce model size (e.g., use 7B instead of 13B)
   - Use fewer GPUs or limit the number of tokens generated

3. Slow generation:
   - Check if the model is running on CPU instead of GPU
   - Reduce beam search parameters or switch to greedy decoding
   - Consider a smaller model variant

Sources: [README.md:246-263](), [SHA256.md:1-7]()

## Limitations

The OpenAI API Server and the underlying Chinese-LLaMA-Alpaca models have some limitations to be aware of:

1. The API mimics OpenAI's API but doesn't implement all features (like streaming responses)
2. Performance depends on the quality of the underlying models
3. Chinese-Alpaca models may produce short responses, especially the Plus versions (Pro versions address this issue)
4. The model might produce content that doesn't align with human values or preferences
5. The server doesn't implement authentication or rate limiting by default

For more robust production deployments, consider adding authentication, rate limiting, and monitoring capabilities.

Sources: [README.md:265-272]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [SHA256.md](SHA256.md)
- [notebooks/gradio_web_demo.ipynb](notebooks/gradio_web_demo.ipynb)
- [pics/banner.png](pics/banner.png)
- [pics/models.png](pics/models.png)
- [pics/screencast.gif](pics/screencast.gif)
- [scripts/training/run_clm_pt_with_peft.py](scripts/training/run_clm_pt_with_peft.py)
- [scripts/training/run_clm_sft_with_peft.py](scripts/training/run_clm_sft_with_peft.py)

</details>



This page explains the training infrastructure and methodology for Chinese-LLaMA and Chinese-Alpaca models. It covers the entire training pipeline including data preparation, vocabulary expansion, pre-training, and instruction fine-tuning. For information about model usage and deployment, see [Model Usage](#2).

## Training Pipeline Overview

The Chinese-LLaMA-Alpaca project uses a three-phase training pipeline: vocabulary expansion, pre-training, and instruction fine-tuning. This approach allows for efficiently enhancing the original LLaMA model's Chinese language capabilities.

### Training Pipeline Diagram

```mermaid
flowchart TD
    origLLaMA["Original LLaMA Model"] --> vocabExp["merge_tokenizers.py: Vocabulary Expansion"]
    vocabExp --> expLLaMA["LLaMA with Expanded Vocabulary"]
    chineseData["Chinese Pre-training Data (.txt files)"] --> preTrain["run_clm_pt_with_peft.py: Pre-training"]
    expLLaMA --> preTrain
    preTrain --> chLLaMA["Chinese LLaMA LoRA Weights"]
    chLLaMA --> insTune["run_clm_sft_with_peft.py: Instruction Fine-tuning"]
    instData["Chinese Instruction Data (.json files)"] --> insTune
    insTune --> chAlpaca["Chinese Alpaca LoRA Weights"]
```

The pipeline begins with vocabulary expansion to add Chinese tokens to the original LLaMA tokenizer. Then, the model with expanded vocabulary undergoes pre-training on Chinese text data to create Chinese-LLaMA. Finally, the Chinese-LLaMA model is instruction fine-tuned on Chinese instruction data to create Chinese-Alpaca.

Both pre-training and instruction fine-tuning use Parameter-Efficient Fine-Tuning (PEFT) with Low-Rank Adaptation (LoRA) to efficiently update the model without modifying all parameters.

Sources: [README.md:237-239](), [README_EN.md:244-250]()

## Data Preparation

### Pre-training Data

Pre-training data consists of Chinese text files (.txt) stored in the dataset directory. The system processes multiple text files, which contain general Chinese text for improving the model's language understanding capabilities.

- Base models (7B, 13B, 33B) are trained on ~20GB of Chinese data
- Plus models are trained on ~120GB of Chinese data

### Instruction Data

Instruction fine-tuning data consists of JSON files containing instruction-response pairs:

- Base Alpaca models use 2-3M instruction samples
- Plus models use 4M instruction samples
- Pro models use 4.3M instruction samples optimized for longer responses

The data is processed using `build_instruction_dataset()` function which creates a dataset suitable for instruction fine-tuning.

Sources: [README.md:98-102](), [scripts/training/run_clm_pt_with_peft.py:457-474](), [scripts/training/run_clm_sft_with_peft.py:310-320]()

## Chinese Tokenization

A critical step in the training process is expanding the original LLaMA's vocabulary to better handle Chinese text.

```mermaid
flowchart TD
    origTokenizer["Original LLaMA Tokenizer (32,000 tokens)"] --> mergeTokenizers["merge_tokenizers.py"]
    chineseTokens["Chinese Tokens"] --> mergeTokenizers
    mergeTokenizers --> expandedTokenizer["Expanded Tokenizer (49,953 tokens)"]
    expandedTokenizer --> llama["Chinese-LLaMA Tokenizer"]
    expandedTokenizer --> padToken["Add Pad Token"]
    padToken --> alpaca["Chinese-Alpaca Tokenizer (49,954 tokens)"]
```

The expanded vocabulary significantly improves encoding/decoding efficiency for Chinese text. Note that Chinese-Alpaca models have one additional padding token compared to Chinese-LLaMA models, making their vocabulary sizes slightly different. These tokenizers must not be mixed in usage.

Sources: [README.md:98-112](), [README_EN.md:96-114]()

## Pre-training Process

Pre-training uses `run_clm_pt_with_peft.py` to continue training the LLaMA model on Chinese text data using the Causal Language Modeling (CLM) objective.

```mermaid
flowchart TD
    main["main(): Entry point"] --> parseArgs["Parse Arguments (ModelArguments, DataTrainingArguments, MyTrainingArguments)"]
    parseArgs --> loadConfig["Load Configuration (AutoConfig)"]
    loadConfig --> loadTokenizer["Load LlamaTokenizer with Expanded Vocabulary"]
    loadTokenizer --> tokenizeData["Tokenize and Process Data (tokenize_function, group_texts)"]
    tokenizeData --> loadModel["Load LLaMA Model (AutoModelForCausalLM)"]
    loadModel --> initPeft["Initialize PEFT with LoRA (target_modules=q_proj,v_proj)"]
    initPeft --> initTrainer["Initialize Trainer with DeepSpeed"]
    initTrainer --> trainModel["Train Model (trainer.train())"]
    trainModel --> saveModel["Save LoRA Weights (SavePeftModelCallback)"]
```

Key aspects of the pre-training process:

1. The script loads the original LLaMA model and tokenizer with expanded vocabulary
2. Text data is tokenized and processed in chunks for causal language modeling
3. PEFT with LoRA targets specific modules (by default `q_proj` and `v_proj`) for efficient fine-tuning
4. The model is trained using the Hugging Face Trainer with DeepSpeed for optimization
5. LoRA weights are saved as `adapter_model.bin` along with configuration

Sources: [scripts/training/run_clm_pt_with_peft.py:320-440]()

## Instruction Fine-tuning Process

Instruction fine-tuning uses `run_clm_sft_with_peft.py` to train the Chinese-LLaMA model on Chinese instruction data.

```mermaid
flowchart TD
    main["main(): Entry point"] --> parseArgs["Parse Arguments (ModelArguments, DataTrainingArguments, MyTrainingArguments)"]
    parseArgs --> loadConfig["Load Configuration (AutoConfig)"]
    loadConfig --> loadTokenizer["Load LlamaTokenizer with Pad Token"]
    loadTokenizer --> buildDataset["Build Instruction Dataset from JSON files"]
    buildDataset --> loadModel["Load Chinese-LLaMA Model (LlamaForCausalLM)"]
    loadModel --> initPeft["Initialize PEFT with LoRA (target_modules=q_proj,v_proj)"]
    initPeft --> initTrainer["Initialize Trainer with DataCollatorForSupervisedDataset"]
    initTrainer --> trainModel["Train Model (trainer.train())"]
    trainModel --> saveModel["Save LoRA Weights (SavePeftModelCallback)"]
```

Key aspects of the instruction fine-tuning process:

1. The script loads the Chinese-LLaMA model and tokenizer (with 49,954 tokens including pad token)
2. Instruction data is processed from JSON files into a suitable format
3. PEFT with LoRA is initialized with the same target modules as pre-training
4. The model is trained using a specialized data collator for supervised instruction following
5. LoRA weights are saved in the same format as pre-training

Sources: [scripts/training/run_clm_sft_with_peft.py:212-439]()

## Training Configuration

The training system uses several key configuration parameters:

### LoRA Configuration

```python
LoraConfig(
    task_type=TaskType.CAUSAL_LM,
    target_modules=target_modules,  # Default: "q_proj,v_proj"
    inference_mode=False,
    r=lora_rank,                    # Default: 8
    lora_alpha=lora_alpha,          # Default: 32.0
    lora_dropout=lora_dropout,      # Default: 0.1
    modules_to_save=modules_to_save
)
```

### Command-line Arguments

Both training scripts accept similar command-line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `--model_name_or_path` | Path to original LLaMA model | Required |
| `--tokenizer_name_or_path` | Path to tokenizer with Chinese tokens | Required |
| `--dataset_dir` | Directory containing training data | Required |
| `--output_dir` | Directory to save model | Required |
| `--trainable` | LoRA target modules | "q_proj,v_proj" |
| `--lora_rank` | Rank of LoRA matrices | 8 |
| `--lora_alpha` | Scale parameter for LoRA | 32.0 |
| `--lora_dropout` | Dropout probability for LoRA | 0.1 |
| `--learning_rate` | Learning rate | 2e-5 |
| `--max_steps` | Maximum training steps | 45000 |
| `--per_device_train_batch_size` | Batch size per GPU | 8 |

Sources: [scripts/training/run_clm_pt_with_peft.py:157-315](), [scripts/training/run_clm_sft_with_peft.py:85-207]()

## Training Output

The training process produces the following files:

```
chinese_llama_lora_7b/
  - adapter_config.json     # LoRA weight configuration file
  - adapter_model.bin       # LoRA weight file
  - special_tokens_map.json # special_tokens_map file
  - tokenizer_config.json   # tokenizer configuration file
  - tokenizer.model         # tokenizer file 
```

These files represent the "delta" between the original LLaMA model and the fine-tuned Chinese-LLaMA or Chinese-Alpaca model. They need to be merged with the original model to create the complete model using the merging scripts provided in the repository.

The SHA256 checksums for these files are documented in SHA256.md to ensure file integrity after downloading.

Sources: [README.md:135-142](), [SHA256.md:51-73]()

## Model Variants and Training Data

The project has released multiple model variants trained on different amounts of data:

| Model Type | Model Size | Pre-training Data | Instruction Data | Notes |
|------------|------------|-------------------|------------------|-------|
| Chinese-LLaMA | 7B/13B/33B | 20GB Chinese data | - | Base model |
| Chinese-LLaMA-Plus | 7B/13B/33B | 120GB Chinese data | - | Enhanced base model |
| Chinese-Alpaca | 7B/13B/33B | Same as LLaMA | 2-3M instructions | Instruction-tuned |
| Chinese-Alpaca-Plus | 7B/13B/33B | Same as LLaMA-Plus | 4M instructions | Enhanced instruction model |
| Chinese-Alpaca-Pro | 7B/13B/33B | Same as LLaMA-Plus | 4.3M optimized instructions | Optimized for longer responses |

Sources: [README.md:120-128](), [README_EN.md:122-128]()

## Hardware Requirements

Training these models requires significant computational resources:

- Pre-training: Multiple high-end GPUs (A100 or similar) with sufficient VRAM
- Instruction fine-tuning: Can be done on fewer GPUs or with lower VRAM using techniques like DeepSpeed and LoRA
- Model merging: Requires enough system RAM to hold the complete model (13-120GB depending on model size)

The project provides a low-resource merging script option for systems with limited memory.

Sources: [README.md:175-182](), [README_EN.md:186-190]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_EN.md](README_EN.md)
- [data/README.md](data/README.md)
- [notebooks/README.md](notebooks/README.md)
- [notebooks/gradio_web_demo.ipynb](notebooks/gradio_web_demo.ipynb)
- [pics/banner.png](pics/banner.png)
- [pics/models.png](pics/models.png)
- [scripts/crawl_prompt.py](scripts/crawl_prompt.py)
- [scripts/langchain/doc.txt](scripts/langchain/doc.txt)
- [scripts/merge_tokenizer/chinese_sp.model](scripts/merge_tokenizer/chinese_sp.model)
- [scripts/training/build_dataset.py](scripts/training/build_dataset.py)
- [scripts/training/ds_zero2_no_offload.json](scripts/training/ds_zero2_no_offload.json)

</details>



This page details the data preparation process for training Chinese-LLaMA and Chinese-Alpaca models. It covers gathering and processing data for both pre-training (enhancing Chinese language capabilities) and instruction fine-tuning (improving instruction-following abilities).

For information about the actual training process using this data, see [Pre-training](#3.2) and [Instruction Fine-tuning](#3.3).

## Data Types Overview

The Chinese-LLaMA-Alpaca project uses two primary types of data:

| Data Type | Purpose | Volume | Model |
|-----------|---------|--------|-------|
| Pre-training data | General Chinese text corpus | 20GB | Chinese-LLaMA (Base) |
| Pre-training data | General Chinese text corpus | 120GB | Chinese-LLaMA-Plus |
| Instruction data | Instruction-response pairs | 2-3M instructions | Chinese-Alpaca (Base) |
| Instruction data | Instruction-response pairs | 4M instructions | Chinese-Alpaca-Plus |
| Instruction data | Instruction-response pairs | 4.3M instructions (optimized for longer responses) | Chinese-Alpaca-Pro |

Sources: [README_EN.md:124-128]()

## Data Preparation Workflow

The following diagram illustrates the overall data preparation workflow:

```mermaid
flowchart TD
    subgraph "Data Sources"
        ChineseCorpus["Chinese Text Corpus\n(20G Base/120G Plus)"]
        GPT["OpenAI GPT-3.5-turbo API"]
        BaseAlpaca["alpaca_data_zh_51k.json"]
        OrigVocab["Original LLaMA Vocabulary"]
    end
    
    subgraph "Data Generation & Processing"
        crawl["crawl_prompt.py"]
        merge_tok["merge_tokenizers.py"]
        build["build_dataset.py"]
    end
    
    subgraph "Processed Data for Training"
        PT_Data["Pre-training Data\nCLM Format"]
        SFT_Data["Instruction Fine-tuning Data\nTokenized Format"]
        ExpVocab["Expanded Chinese Vocabulary\n(49953/49954 tokens)"]
    end
    
    ChineseCorpus --> PT_Data
    GPT --> crawl
    crawl --> NewInstructions["Generated Instruction Data"]
    BaseAlpaca --> SFT_Data
    NewInstructions --> SFT_Data
    OrigVocab --> merge_tok
    merge_tok --> ExpVocab
    build --> SFT_Data
```

Sources: [README_EN.md:243-245](), [README_EN.md:97-104](), [scripts/crawl_prompt.py]()

## Pre-training Data

### Data Format and Sources

Pre-training data consists of general Chinese text used for continued pre-training of the LLaMA model. The data follows the format suitable for causal language modeling (CLM) tasks.

A sample of this format is provided in `pt_sample_data.txt`. The actual pre-training data, which is significantly larger (20GB for base models and 120GB for Plus models), consists of various Chinese text corpora.

Sources: [data/README.md:9-13](), [README_EN.md:124-128]()

## Instruction Fine-tuning Data

### Data Sources

The instruction data used for fine-tuning Chinese-Alpaca models comes from:

1. **Existing Dataset**: `alpaca_data_zh_51k.json` - Contains 51,000 instruction-response pairs crawled from ChatGPT (gpt-3.5-turbo)
2. **Generated Data**: Additional instruction data created using the `crawl_prompt.py` script

Sources: [data/README.md:3-7]()

### Data Generation with crawl_prompt.py

The `crawl_prompt.py` script generates diverse instruction-response pairs by:

1. Creating a system prompt requesting varied instruction-response pairs
2. Using OpenAI's API (GPT-3.5-turbo) to generate data
3. Collecting the generated pairs in JSON format

The script ensures diversity by including various topics and task types:

```mermaid
flowchart TD
    start["Start crawl_prompt.py"] --> create["Create system prompt with randomized elements"]
    create --> topics["Include random topics:\nscience, entertainment, sports, etc."]
    create --> tasks["Include random task types:\ngeneration, classification, QA, etc."]
    create --> rules["Set other requirements:\nrealistic scenarios, Chinese language, etc."]
    topics --> prompt["Final system prompt"]
    tasks --> prompt
    rules --> prompt
    prompt --> api["Send to OpenAI GPT-3.5-turbo API"]
    api --> json["Receive JSON-formatted instruction data"]
    json --> save["Save to output file"]
```

The system prompt includes requirements like:
- Diverse topics (randomly selected from a predefined list)
- Various task types (open-ended generation, classification, Q&A, etc.)
- Realistic scenarios
- Proper Chinese language usage

Sources: [scripts/crawl_prompt.py:10-28]()

### Data Format and Structure

Instruction data follows a JSON format with these fields:

```json
{
  "instruction": "The task or instruction",
  "input": "Additional context or input (optional)",
  "output": "The expected response"
}
```

For example:
```json
{
  "instruction": "解释量子力学的基本原理",
  "input": "",
  "output": "量子力学是描述微观粒子行为的物理理论..."
}
```

Sources: [scripts/training/build_dataset.py:31-36]()

### Processing Pipeline

The instruction data processing is handled by `build_dataset.py`, which transforms raw JSON instruction data into tokenized examples ready for training:

```mermaid
flowchart LR
    json["Instruction JSON Files"] --> build["build_dataset.py: build_instruction_dataset()"]
    
    subgraph "build_dataset.py Processing Pipeline"
        load["Load JSON Data"]
        tokenize["tokenization() Function"]
        cache["Cache Processed Dataset"]
    end
    
    build --> load
    load --> tokenize
    
    subgraph "tokenization() Function"
        format["Format with PROMPT_TEMPLATE"]
        tokenize_text["Tokenize Sources & Targets"]
        create_inputs["Create input_ids"]
        create_labels["Create labels with IGNORE_INDEX"]
    end
    
    tokenize --> format
    format --> tokenize_text
    tokenize_text --> create_inputs
    tokenize_text --> create_labels
    create_inputs --> results["Return {input_ids, labels}"]
    create_labels --> results
    
    tokenize --> cache
    cache --> dataset["Cached Dataset for Training"]
```

Key processing steps:

1. **Loading the data**: Reading JSON instruction files
2. **Formatting with template**: Using the predefined PROMPT_TEMPLATE to format instructions
3. **Tokenization**: Converting text to token IDs
4. **Creating training examples**: Generating input_ids and labels
5. **Caching**: Saving processed data to disk for efficient reuse

Sources: [scripts/training/build_dataset.py:21-86]()

#### Prompt Template

The instruction formatting uses the following template defined in `build_dataset.py`:

```
Below is an instruction that describes a task.
Write a response that appropriately completes the request.

### Instruction:
{instruction}

### Response: 
```

If both `instruction` and `input` are provided, they are combined with a newline.

Sources: [scripts/training/build_dataset.py:15-19](), [scripts/training/build_dataset.py:31-36]()

#### Tokenization and Input Processing

The tokenization function in `build_dataset.py` handles the conversion of text to token IDs:

```mermaid
flowchart TD
    start["Input: instruction, input, output"] --> combine["If input exists:\ninstruction = instruction + '\\n' + input"]
    combine --> source["source = PROMPT_TEMPLATE.format(instruction=instruction)"]
    combine --> target["target = output + EOS_TOKEN"]
    source --> tokenize["Tokenize source and target"]
    target --> tokenize
    tokenize --> combine_tokens["Combine source and target tokens"]
    combine_tokens --> create_labels["Create labels:\n- IGNORE_INDEX for source tokens\n- Target tokens for target"]
    create_labels --> result["Return: {input_ids, labels}"]
```

The key components:

1. **Source**: The formatted instruction (with prompt template)
2. **Target**: The expected output with an EOS (end-of-sequence) token
3. **Labels**: Contains IGNORE_INDEX (-100) for source tokens and target token IDs for target tokens

This format ensures the model learns to generate the target text based on the instruction but is not penalized for tokens in the source input.

Sources: [scripts/training/build_dataset.py:27-53]()

### Data Collation

The `DataCollatorForSupervisedDataset` class handles batching by:
1. Padding sequences to the same length
2. Creating attention masks
3. Preparing inputs for the training process

Sources: [scripts/training/build_dataset.py:88-104]()

## Vocabulary Expansion

For better Chinese language support, the project expands the original LLaMA vocabulary with additional Chinese tokens using `merge_tokenizers.py`.

The vocabulary sizes are:
- Chinese-LLaMA: 49,953 tokens (Original LLaMA vocabulary + Chinese tokens)
- Chinese-Alpaca: 49,954 tokens (Chinese-LLaMA vocabulary + pad token)

This vocabulary expansion is critical for efficiently representing Chinese text and reducing tokenization fragmentation that would occur with the original LLaMA vocabulary.

For detailed information about the tokenization process, see [Chinese Tokenization](#3.4).

Sources: [README_EN.md:97-104](), [README_EN.md:243-245]()

## Key Files and Their Roles

| File | Purpose |
|------|---------|
| `alpaca_data_zh_51k.json` | Base instruction dataset with 51k examples |
| `pt_sample_data.txt` | Sample pre-training data |
| `crawl_prompt.py` | Generates additional instruction data using OpenAI API |
| `merge_tokenizers.py` | Expands vocabulary for better Chinese support |
| `build_dataset.py` | Processes instruction data for training |

Sources: [data/README.md:3-13](), [scripts/crawl_prompt.py](), [scripts/training/build_dataset.py](), [README_EN.md:243-245]()

---

# Page: Pre-training

# Pre-training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/finetune_chinese_alpaca_lora.ipynb](notebooks/finetune_chinese_alpaca_lora.ipynb)
- [notebooks/pretrain_chinese_llama_lora.ipynb](notebooks/pretrain_chinese_llama_lora.ipynb)
- [scripts/training/run_clm_pt_with_peft.py](scripts/training/run_clm_pt_with_peft.py)
- [scripts/training/run_clm_sft_with_peft.py](scripts/training/run_clm_sft_with_peft.py)
- [scripts/training/run_pt.sh](scripts/training/run_pt.sh)
- [scripts/training/run_sft.sh](scripts/training/run_sft.sh)

</details>



This page documents the pre-training system used in Chinese-LLaMA-Alpaca-3 to enhance the LLaMA base model with Chinese language capabilities. The pre-training process involves continuing the language model training on Chinese text data, which improves the model's understanding and generation of Chinese text.

For information about instruction fine-tuning after pre-training, see [Instruction Fine-tuning](#3.3).

## System Overview

Pre-training in Chinese-LLaMA-Alpaca-3 uses Parameter-Efficient Fine-Tuning (PEFT) with Low-Rank Adaptation (LoRA) to efficiently adapt the original LLaMA model for Chinese language. This approach allows training with considerably reduced computational resources compared to full fine-tuning while maintaining high-quality results.

### Pre-training Architecture

```mermaid
flowchart TD
    subgraph "Input Components"
        BaseLLaMA["Base LLaMA Model"]
        ChineseTokenizer["Chinese LLaMA Tokenizer"]
        TextData["Chinese Text Data (.txt files)"]
    end

    subgraph "run_clm_pt_with_peft.py Pipeline"
        DataProcessing["Data Processing"]
        TokenizeFunc["tokenize_function()"]
        GroupTextsFunc["group_texts()"]
        LoadModel["Load Model & Config"]
        PEFTConfig["Configure LoRA Parameters"]
        Train["Train with DeepSpeed"]
        SaveCallback["SavePeftModelCallback"]
    end

    TextData --> DataProcessing
    DataProcessing --> TokenizeFunc
    TokenizeFunc --> GroupTextsFunc
    GroupTextsFunc --> TrainDataset["Training Dataset"]
    
    BaseLLaMA --> LoadModel
    ChineseTokenizer --> LoadModel
    
    LoadModel --> PEFTConfig
    PEFTConfig --> LoRAModel["PEFT Model with LoRA"]
    
    TrainDataset --> Train
    LoRAModel --> Train
    
    Train --> SaveCallback
    SaveCallback --> OutputAdapter["LoRA Adapter (pt_lora_model)"]
```

Sources:
- [scripts/training/run_clm_pt_with_peft.py:62-82]()
- [scripts/training/run_clm_pt_with_peft.py:312-321]()

## Data Preparation and Processing

### Data Format Requirements

The pre-training system accepts plain text files (*.txt) containing Chinese text. These files should be placed in a directory specified by the `dataset_dir` parameter.

### Processing Pipeline

1. **Data Loading**: Text files are loaded using the HuggingFace Datasets library
2. **Tokenization**: Text is tokenized using the Chinese LLaMA tokenizer
3. **Chunking**: Tokenized text is grouped into chunks of fixed length (controlled by `block_size`, default 512 tokens)
4. **Train/Validation Split**: A small percentage of data is set aside for validation (controlled by `validation_split_percentage`)

```mermaid
flowchart LR
    TextFiles["Text Files (.txt)"] --> LoadDataset["load_dataset()"]
    LoadDataset --> TokenizeDataset["tokenize_function() \n Line 414-423"]
    TokenizeDataset --> GroupChunks["group_texts() \n Line 442-456"]
    GroupChunks --> Datasets["Train/Validation Datasets"]
```

Sources:
- [scripts/training/run_clm_pt_with_peft.py:414-423]()
- [scripts/training/run_clm_pt_with_peft.py:442-456]()
- [scripts/training/run_clm_pt_with_peft.py:457-503]()

## Model Configuration

The pre-training system utilizes LoRA to efficiently adapt the model for Chinese language understanding.

### LoRA Configuration

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `lora_rank` | 8 | Rank of the LoRA update matrices |
| `lora_alpha` | 32 | Scaling factor for LoRA adapters |
| `lora_dropout` | 0.05 | Dropout probability for LoRA layers |
| `trainable` | q_proj,v_proj,k_proj,o_proj,gate_proj,down_proj,up_proj | Transformer modules to apply LoRA to |
| `modules_to_save` | embed_tokens,lm_head | Modules to fully fine-tune |

```mermaid
flowchart TD
    subgraph "LoRA Configuration"
        LoRAParams["LoRAConfig Object"]
        TargetModules["target_modules: 
        q_proj, v_proj, k_proj, o_proj, 
        gate_proj, down_proj, up_proj"]
        LoRAHyperparams["Hyperparameters:
        r=8, alpha=32, dropout=0.05"]
        SaveModules["modules_to_save:
        embed_tokens, lm_head"]
    end

    subgraph "Model Loading"
        LlamaModel["LlamaForCausalLM"]
    end

    LoRAParams --> |"Creates"| PeftModel["get_peft_model()"]
    TargetModules --> LoRAParams
    LoRAHyperparams --> LoRAParams
    SaveModules --> LoRAParams
    LlamaModel --> PeftModel
```

Sources:
- [scripts/training/run_clm_pt_with_peft.py:565-582]()
- [scripts/training/run_pt.sh:1-7]()

## Training Process

### DeepSpeed Integration

The system uses DeepSpeed for efficient distributed training, configured through a JSON file specified by `deepspeed_config_file` parameter.

### Training Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `learning_rate` | 2e-4 | Initial learning rate |
| `lr_scheduler_type` | cosine | Learning rate scheduler type |
| `warmup_ratio` | 0.05 | Portion of steps for learning rate warmup |
| `weight_decay` | 0.01 | Weight decay regularization factor |
| `gradient_accumulation_steps` | 8 | Number of steps to accumulate gradients |
| `block_size` | 512 | Maximum sequence length |
| `per_device_train_batch_size` | 1 | Batch size per GPU for training |
| `save_steps` | 200 | Save checkpoint every this many steps |

### Model Training and Saving

The training loop uses the HuggingFace Trainer with a custom `SavePeftModelCallback` that handles saving the LoRA adapter at regular intervals and at the end of training.

```mermaid
flowchart TD
    TrainerInit["Initialize Trainer"] --> AddCallback["Add SavePeftModelCallback"]
    AddCallback --> StartTraining["trainer.train()"]
    StartTraining --> |"At save_steps intervals"| SaveCheckpoint["Save Checkpoint"]
    StartTraining --> |"On training completion"| SaveFinal["Save Final Model"]
    
    SaveCheckpoint --> LoRAAdapter["LoRA Adapter (pt_lora_model)"]
    SaveFinal --> LoRAAdapter
```

Sources:
- [scripts/training/run_clm_pt_with_peft.py:590-602]()
- [scripts/training/run_clm_pt_with_peft.py:604-621]()
- [scripts/training/run_clm_pt_with_peft.py:62-82]()
- [scripts/training/run_pt.sh:19-55]()

## Command-Line Interface

The project provides a shell script `run_pt.sh` that simplifies running the pre-training process. This script sets up all necessary parameters and executes the `run_clm_pt_with_peft.py` script with the appropriate arguments.

```mermaid
flowchart LR
    subgraph "run_pt.sh"
        SetParams["Set Parameters"] --> RunCommand["torchrun --nproc_per_node 1 run_clm_pt_with_peft.py"]
    end
    
    subgraph "Parameters"
        ModelPaths["Model Paths:
        - pretrained_model
        - chinese_tokenizer_path"]
        DataPaths["Data Paths:
        - dataset_dir
        - data_cache"]
        LoRAParams["LoRA Parameters:
        - lora_rank, lora_alpha
        - lora_trainable
        - modules_to_save"]
        TrainingParams["Training Parameters:
        - learning_rate, batch_size
        - steps, epochs
        - optimization settings"]
    end

    ModelPaths --> SetParams
    DataPaths --> SetParams
    LoRAParams --> SetParams
    TrainingParams --> SetParams
    
    RunCommand --> Output["Output:
    LoRA Adapter (pt_lora_model)"]
```

Sources:
- [scripts/training/run_pt.sh:1-55]()

## Running Pre-training

### Example Usage

To run pre-training, you need to:

1. Set the parameters in `run_pt.sh`:
   - `pretrained_model`: Path to the base LLaMA model
   - `chinese_tokenizer_path`: Path to the Chinese LLaMA tokenizer 
   - `dataset_dir`: Directory containing text files for pre-training
   - Other parameters as needed

2. Execute the script:
   ```bash
   bash scripts/training/run_pt.sh
   ```

### Practical Example

The repository includes a Jupyter notebook `notebooks/pretrain_chinese_llama_lora.ipynb` that demonstrates a simplified pre-training workflow with sample data.

Sources:
- [notebooks/pretrain_chinese_llama_lora.ipynb:263-272]()

## Output and Usage

### LoRA Adapter Output

The pre-training process produces a LoRA adapter (stored in the `pt_lora_model` directory) containing:
- LoRA weights (`adapter_model.bin`)
- LoRA configuration (`adapter_config.json`)
- Tokenizer files

### Usage Options

The pre-trained LoRA adapter can be used in two ways:

1. **Merged with base model**: The adapter can be merged with the base LLaMA model to create a full Chinese-LLaMA model using `merge_llama_with_chinese_lora.py`

2. **Direct use with PEFT**: The adapter can be loaded with the base model using the PEFT library for efficient inference without creating a merged model

The pre-trained Chinese-LLaMA model can then be used directly or further fine-tuned into Chinese-Alpaca for instruction following.

Sources:
- [scripts/training/run_clm_pt_with_peft.py:69-71]()
- [scripts/training/run_clm_pt_with_peft.py:78-81]()

---

# Page: Instruction Fine-tuning

# Instruction Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/finetune_chinese_alpaca_lora.ipynb](notebooks/finetune_chinese_alpaca_lora.ipynb)
- [notebooks/pretrain_chinese_llama_lora.ipynb](notebooks/pretrain_chinese_llama_lora.ipynb)
- [scripts/training/run_clm_pt_with_peft.py](scripts/training/run_clm_pt_with_peft.py)
- [scripts/training/run_clm_sft_with_peft.py](scripts/training/run_clm_sft_with_peft.py)
- [scripts/training/run_pt.sh](scripts/training/run_pt.sh)
- [scripts/training/run_sft.sh](scripts/training/run_sft.sh)

</details>



This page documents the process of instruction fine-tuning to convert a base Chinese-LLaMA model into an instruction-following Chinese-Alpaca model. Instruction fine-tuning is a critical step in the model development pipeline that teaches language models to follow specific instructions by training on instruction-response pairs.

For information about the initial pre-training of Chinese LLaMA models, see [Pre-training](#3.2). For information about using the fine-tuned models, see [Inference Methods](#2.3).

## Overview of Instruction Fine-tuning

Instruction fine-tuning adapts a pre-trained language model to respond appropriately to instructions. In this project, the process uses Low-Rank Adaptation (LoRA) to efficiently fine-tune large language models with minimal computational resources.

```mermaid
flowchart TD
    subgraph "Instruction Fine-tuning Process"
        A["Chinese-LLaMA Base Model"] --> B["Apply LoRA"]
        C["Instruction Data<br>(alpaca_data_zh_51k.json)"] --> D["Tokenize & Process"]
        D --> E["Fine-tune with run_clm_sft_with_peft.py"]
        B --> E
        E --> F["Chinese-Alpaca<br>LoRA Weights"]
    end
    
    classDef model fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef data fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px
    
    class A,F model
    class C,D data
    class B,E process
```

Sources: [notebooks/finetune_chinese_alpaca_lora.ipynb:10-12](), [scripts/training/run_clm_sft_with_peft.py:17-21]()

## Data Structure for Instruction Tuning

The fine-tuning process uses instruction-response pair data formatted in a specific way. Each example contains an instruction and the desired response.

```mermaid
flowchart TD
    A["Instruction Dataset JSON"] --> B["Process Dataset"]
    B --> C["build_instruction_dataset()"]
    C --> D["DataCollatorForSupervisedDataset"]
    D --> E["Training Loop"]
    
    subgraph "Example Format"
        F["System Prompt"] --> G["### Instruction:<br>User query in Chinese"]
        G --> H["### Response:<br>Model answer in Chinese"]
    end
```

Sources: [scripts/training/run_clm_sft_with_peft.py:310-336]()

Example training data format:
```
<s> Below is an instruction that describes a task. Write a response that appropriately completes the request.

### Instruction:
我们如何在日常生活中减少用水？

### Response:  
1. 使用节水装置，如节水淋浴喷头和水龙头。 
2. 使用水箱或水桶收集家庭废水，例如洗碗和洗浴。
...
</s>
```

## LoRA Configuration and Training Architecture

The project uses Parameter-Efficient Fine-Tuning (PEFT) with LoRA to update only a small subset of parameters while keeping most of the model frozen.

```mermaid
flowchart TD
    subgraph "LoRA Fine-tuning Architecture"
        A["LlamaForCausalLM<br>(Frozen Base Model)"] --> B["PEFT/LoRA Adapter"]
        B --> C{{"Target Modules"}}
        C --> D["q_proj"]
        C --> E["v_proj"]
        C --> F["k_proj"]
        C --> G["o_proj"]
        C --> H["gate_proj"]
        C --> I["down_proj"]
        C --> J["up_proj"]
        K["SavePeftModelCallback"] --> L["Save LoRA Weights"]
    end
```

Sources: [scripts/training/run_clm_sft_with_peft.py:369-386](), [scripts/training/run_sft.sh:1-7]()

Key LoRA parameters used in the fine-tuning script:

| Parameter | Typical Value | Description |
|-----------|---------------|-------------|
| `lora_rank` | 8 | Dimensionality of low-rank matrices |
| `lora_alpha` | 32 | Scaling factor for LoRA weights |
| `lora_dropout` | 0.05 | Dropout probability for LoRA layers |
| `trainable` | q_proj,v_proj,k_proj,o_proj,gate_proj,down_proj,up_proj | Layers to apply LoRA to |
| `modules_to_save` | embed_tokens,lm_head | Additional modules to save separately |

Sources: [scripts/training/run_sft.sh:1-7](), [scripts/training/run_clm_sft_with_peft.py:378-386]()

## Running the Fine-tuning Script

The repository provides a shell script wrapper and a Python script for instruction fine-tuning:

### Using run_sft.sh

```bash
# Configure key parameters in run_sft.sh
lr=1e-4
lora_rank=8
lora_alpha=32
lora_trainable="q_proj,v_proj,k_proj,o_proj,gate_proj,down_proj,up_proj"
modules_to_save="embed_tokens,lm_head"
lora_dropout=0.05

# Execute the script
bash run_sft.sh
```

Sources: [scripts/training/run_sft.sh:1-60]()

### Using run_clm_sft_with_peft.py Directly

```bash
torchrun --nnodes 1 --nproc_per_node 1 run_clm_sft_with_peft.py \
    --model_name_or_path /path/to/llama/model \
    --tokenizer_name_or_path /path/to/tokenizer \
    --dataset_dir /path/to/instruction/data \
    --lora_rank 8 \
    --lora_alpha 32 \
    --trainable "q_proj,v_proj,k_proj,o_proj,gate_proj,down_proj,up_proj" \
    --modules_to_save "embed_tokens,lm_head" \
    --fp16 \
    --output_dir /path/to/output
```

Sources: [scripts/training/run_clm_sft_with_peft.py:212-440]()

## Script Components and Workflow

The main fine-tuning script (`run_clm_sft_with_peft.py`) follows this workflow:

```mermaid
flowchart TD
    A["Parse Arguments"] --> B["Setup Logging"]
    B --> C["Load Tokenizer"]
    C --> D["Load & Process Dataset"]
    D --> E["Load Base Model"]
    E --> F["Apply LoRA Config"]
    F --> G["Initialize Trainer"]
    G --> H["Train Model"]
    H --> I["Save LoRA Weights"]
    I --> J["Evaluate if Specified"]
    
    subgraph "Model Components"
        K["ModelArguments"] --- L["DataTrainingArguments"]
        L --- M["MyTrainingArguments"]
        M --- N["SavePeftModelCallback"]
    end
```

Sources: [scripts/training/run_clm_sft_with_peft.py:212-240](), [scripts/training/run_clm_sft_with_peft.py:396-437]()

### Key Script Components

1. **ArgumentParser**: Handles command-line arguments through `HfArgumentParser`
2. **Data Processing**: Uses `build_instruction_dataset` to prepare the instruction data
3. **Model Loading**: Loads the base LlamaForCausalLM model
4. **PEFT Configuration**: Applies LoRA configuration to the model
5. **Training**: Uses the Hugging Face Trainer with DeepSpeed integration
6. **Callback**: Custom `SavePeftModelCallback` to save PEFT model weights

Sources: [scripts/training/run_clm_sft_with_peft.py:63-82](), [scripts/training/run_clm_sft_with_peft.py:310-336](), [scripts/training/run_clm_sft_with_peft.py:344-364]()

## Example Notebook for Fine-tuning

The repository includes a Jupyter notebook `finetune_chinese_alpaca_lora.ipynb` that demonstrates a simplified fine-tuning process.

```mermaid
flowchart TD
    A["Install Dependencies"] --> B["Clone Repository"]
    B --> C["Prepare Data Files"]
    C --> D["Run Fine-tuning Script"]
    D --> E["Get Fine-tuned LoRA Weights"]
```

Sources: [notebooks/finetune_chinese_alpaca_lora.ipynb:10-269]()

## Training Configuration and Hyperparameters

The fine-tuning script uses specific hyperparameters that differ from those used in pre-training:

| Parameter | Instruction Fine-tuning | Pre-training |
|-----------|-------------------------|-------------|
| Learning Rate | 1e-4 | 2e-4 |
| Warmup Ratio | 0.03 | 0.05 |
| Weight Decay | 0 | 0.01 |
| Scheduler | cosine | cosine |
| Max Sequence Length | 512 | 512 |

Sources: [scripts/training/run_sft.sh:1-59](), [scripts/training/run_pt.sh:1-55]()

## Output Files and Next Steps

After successful fine-tuning, the following files are saved in the output directory:

1. `sft_lora_model/adapter_model.bin` - The LoRA weights
2. `sft_lora_model/adapter_config.json` - Configuration for the LoRA adapter
3. Tokenizer files - For tokenization during inference

These files can be used to merge the LoRA weights with the base model (see [Model Merging](#2.2)) or for direct inference (see [Inference Methods](#2.3)).

Sources: [scripts/training/run_clm_sft_with_peft.py:70-81]()

## Comparison with Pre-training

Instruction fine-tuning (SFT) and pre-training serve different purposes in the model development pipeline:

| Aspect | Instruction Fine-tuning (SFT) | Pre-training |
|--------|-------------------------------|-------------|
| Purpose | Teach model to follow instructions | Improve general language capabilities |
| Input Data | Instruction-response pairs | General text corpora |
| Training Objective | Generate responses to instructions | Next token prediction |
| Script | `run_clm_sft_with_peft.py` | `run_clm_pt_with_peft.py` |
| Output Model | Chinese-Alpaca | Chinese-LLaMA |
| Typical Dataset Size | Thousands to millions of examples | Tens to hundreds of GB of text |

Sources: [scripts/training/run_clm_sft_with_peft.py:1-442](), [scripts/training/run_clm_pt_with_peft.py:1-642]()

## Requirements and System Configuration

For successful instruction fine-tuning, these requirements are recommended:

| Resource | Minimum | Recommended |
|----------|---------|-------------|
| GPU Memory | 24GB | 40GB+ |
| CPU RAM | 16GB | 32GB+ |
| Storage | 100GB | 200GB+ |
| Python | 3.8+ | 3.10 |
| Key Libraries | transformers, peft, datasets, torch | Same with latest versions |

The script supports DeepSpeed for distributed training and memory optimization, making it possible to train on hardware with limited memory.

Sources: [scripts/training/run_sft.sh:18-20](), [notebooks/finetune_chinese_alpaca_lora.ipynb:25-213]()

---

# Page: Chinese Tokenization

# Chinese Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [SHA256.md](SHA256.md)
- [notebooks/gradio_web_demo.ipynb](notebooks/gradio_web_demo.ipynb)
- [pics/banner.png](pics/banner.png)
- [pics/models.png](pics/models.png)
- [pics/screencast.gif](pics/screencast.gif)
- [scripts/langchain/langchain_sum.py](scripts/langchain/langchain_sum.py)
- [scripts/merge_tokenizer/merge_tokenizers.py](scripts/merge_tokenizer/merge_tokenizers.py)
- [scripts/openai_server_demo/README.md](scripts/openai_server_demo/README.md)

</details>



This page documents the Chinese tokenization system used in the Chinese-LLaMA-Alpaca project. It explains how the original LLaMA tokenizer was extended to support efficient Chinese text encoding, the merging process, and the performance implications of the expanded vocabulary.

## Purpose and Scope

The Chinese-LLaMA-Alpaca project extends the original LLaMA models to better handle Chinese text by expanding the vocabulary to include Chinese tokens. This page focuses specifically on the tokenization aspect - how Chinese characters are processed and encoded for the model to understand. For information about training the models, see [Pre-training](#3.2) and [Instruction Fine-tuning](#3.3).

## Introduction to Tokenization in LLMs

Tokenization is the process of converting raw text into tokens that can be processed by a language model. For large language models like LLaMA, efficient tokenization is crucial for both performance and language understanding.

```mermaid
flowchart TB
    subgraph "Tokenization Process"
        A["Raw Text"]
        B["Tokenizer"]
        C["Token IDs"]
        D["LLM Model"]
        
        A --> B
        B --> C
        C --> D
    end

    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
```

Sources: README.md, scripts/merge_tokenizer/merge_tokenizers.py

## Challenges with Chinese Tokenization

Unlike English, which can be tokenized relatively efficiently using whitespace and punctuation as delimiters, Chinese text presents several unique challenges:

1. Chinese text does not use whitespace between words
2. Single Chinese characters often carry more semantic meaning than single Latin characters
3. The original LLaMA tokenizer has limited coverage of Chinese characters, leading to inefficient tokenization

Without proper Chinese tokenization, models would need to represent Chinese characters as byte sequences, resulting in:
- More tokens per sentence
- Degraded model performance
- Inefficient processing of Chinese text

Sources: README.md:20-27

## Chinese Vocabulary Expansion

The Chinese-LLaMA-Alpaca project addressed this issue by expanding the original LLaMA vocabulary to include Chinese tokens:

```mermaid
flowchart LR
    subgraph "Vocabulary Expansion"
        A["Original LLaMA Tokenizer"]
        B["Chinese SP Model"]
        C["Merged Tokenizer"]
        
        A --> |"Merge Process"| C
        B --> |"Add New Tokens"| C
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
```

Sources: README.md:20-26, scripts/merge_tokenizer/merge_tokenizers.py

## Tokenizer Merging Process

The tokenizer merging process is implemented in the `merge_tokenizers.py` script. This process combines the original LLaMA tokenizer with a separately trained Chinese SentencePiece model.

```mermaid
sequenceDiagram
    participant "LLaMA Tokenizer" as LT
    participant "merge_tokenizers.py" as MTP
    participant "Chinese SP Model" as CSP
    participant "Chinese-LLaMA Tokenizer" as CLT
    
    MTP->>LT: Load original tokenizer
    MTP->>CSP: Load Chinese SentencePiece model
    MTP->>LT: Extract SentencePiece protobuf
    MTP->>CSP: Extract SentencePiece protobuf
    MTP->>MTP: Create set of LLaMA tokens
    MTP->>MTP: Add Chinese tokens not in LLaMA
    MTP->>CLT: Save merged tokenizer
    MTP->>MTP: Test tokenization results
```

Sources: scripts/merge_tokenizer/merge_tokenizers.py:15-66

### Implementation Details

The implementation follows these key steps:

1. Load the original LLaMA tokenizer and Chinese SentencePiece model
2. Extract the SentencePiece protobuf from both
3. Create a set of tokens from the LLaMA tokenizer
4. Add tokens from the Chinese model that aren't already in the LLaMA tokenizer
5. Save the merged model as a new tokenizer

```mermaid
flowchart TD
    A["Load LLaMA and Chinese SP Models"]
    B["Extract SP Protobufs"]
    C["Create Set of LLaMA Tokens"]
    D["For each Chinese Token"]
    E{"Token in LLaMA?"}
    F["Add to LLaMA Tokenizer"]
    G["Save Merged Tokenizer"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E -->|"No"| F
    E -->|"Yes"| D
    F --> D
    D --> G
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
```

Sources: scripts/merge_tokenizer/merge_tokenizers.py:31-53

## Tokenizer Differences

The project maintains different tokenizers for different models:

| Model Type | Vocabulary Size | Special Features |
|------------|----------------|------------------|
| Original LLaMA | 32,000 | Limited Chinese support |
| Chinese-LLaMA | 49,953 | Expanded Chinese vocabulary |
| Chinese-Alpaca | 49,954 | Same as Chinese-LLaMA + pad token |

Note that Alpaca models have one additional token (pad token) compared to LLaMA models, so their tokenizers should not be mixed.

Sources: README.md:96-112, SHA256.md:42-49

## Tokenization Comparison

The expanded vocabulary leads to more efficient tokenization of Chinese text. Here's a comparison of how the original and Chinese-LLaMA tokenizers process the same text:

```mermaid
flowchart LR
    subgraph "Chinese Text"
        CT["白日依山尽，黄河入海流。欲穷千里目，更上一层楼。"]
    end
    
    subgraph "Original LLaMA Tokenizer"
        OT["Many byte-level tokens (inefficient)"]
    end
    
    subgraph "Chinese-LLaMA Tokenizer"
        CLT["Fewer character/word-level tokens (efficient)"]
    end
    
    CT --> OT
    CT --> CLT
    
    style CT fill:white,stroke:black
    style OT fill:white,stroke:black
    style CLT fill:white,stroke:black
```

Sources: scripts/merge_tokenizer/merge_tokenizers.py:62-66

## Merge Tokenizers Script

The `merge_tokenizers.py` script is the key component for generating the expanded tokenizer. It takes two inputs:

1. The original LLaMA tokenizer directory (`--llama_tokenizer_dir`)
2. The Chinese SentencePiece model file (`--chinese_sp_model_file`)

The script outputs a merged tokenizer in both SentencePiece and Hugging Face formats.

Sources: scripts/merge_tokenizer/merge_tokenizers.py:5-53

## Technical Implications

The expanded vocabulary provides several benefits:

1. **Tokenization Efficiency**: Chinese text requires fewer tokens to represent, which means the model can process longer Chinese texts within the same context window.

2. **Improved Understanding**: Better tokenization leads to better semantic understanding of Chinese text, as the model can work with more natural linguistic units.

3. **Performance Gains**: The technical report associated with this project ([Cui, Yang, and Yao, 2023]) shows significant improvements in Chinese language understanding compared to the original LLaMA models.

Sources: README.md:20-32, README.md:220-237

## System Integration

The tokenizer is a crucial component in the overall system architecture, affecting both training and inference:

```mermaid
flowchart TD
    subgraph "Training System"
        MT["merge_tokenizers.py"]
        PT["Pre-training"]
        SFT["Instruction Fine-tuning"]
    end
    
    subgraph "Inference System"
        IF["Inference Tools"]
        HF["Transformers"]
        LC["llama.cpp"]
        API["API Server"]
    end
    
    MT --> PT
    MT --> SFT
    PT --> IF
    SFT --> IF
    IF --> HF
    IF --> LC
    IF --> API
    
    style MT fill:white,stroke:black
    style PT fill:white,stroke:black
    style SFT fill:white,stroke:black
    style IF fill:white,stroke:black
    style HF fill:white,stroke:black
    style LC fill:white,stroke:black
    style API fill:white,stroke:black
```

Sources: README.md:122-148, README.md:185-203

## Practical Considerations

When working with Chinese-LLaMA and Chinese-Alpaca models, it's important to be aware of the tokenizer differences:

1. Ensure you're using the matching tokenizer for your model (LLaMA or Alpaca)
2. Be aware that Alpaca models have one additional token (the pad token)
3. Don't mix LLaMA and Alpaca tokenizers, as mentioned in the README

Also note that the improved tokenization efficiency allows for processing longer Chinese texts within the same context window, which can be particularly useful for applications like document summarization.

Sources: README.md:98-112, scripts/langchain/langchain_sum.py:18-64

## Summary

The Chinese tokenization system is a key innovation in the Chinese-LLaMA-Alpaca project, enabling efficient processing of Chinese text by large language models. By expanding the vocabulary to include Chinese tokens, the project significantly improves the model's ability to understand and generate Chinese text, making it more useful for Chinese language applications.

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SHA256.md](SHA256.md)
- [examples/README.md](examples/README.md)
- [pics/screencast.gif](pics/screencast.gif)
- [scripts/ceval/eval.py](scripts/ceval/eval.py)
- [scripts/ceval/evaluator.py](scripts/ceval/evaluator.py)
- [scripts/ceval/llama_evaluator.py](scripts/ceval/llama_evaluator.py)
- [scripts/ceval/subject_mapping.json](scripts/ceval/subject_mapping.json)

</details>



This page describes the evaluation methodology and benchmarks used to assess the performance of Chinese-LLaMA and Chinese-Alpaca models. It covers both subjective generation quality assessments and objective benchmarks, with a focus on the C-Eval methodology for quantitative performance evaluation.

## Overview of Evaluation Methods

The Chinese-LLaMA-Alpaca project employs two complementary evaluation approaches:

1. **Subjective Generation Quality Assessment**: Evaluates the model's text generation capabilities on various tasks through manual review and comparison.
2. **Objective Benchmark Testing**: Measures performance on standardized tests with clear right/wrong answers, particularly using the C-Eval benchmark for Chinese language understanding.

```mermaid
flowchart LR
    subgraph "Evaluation Methods"
        subjective["Subjective Assessment"]
        objective["Objective Benchmarks"]
    end

    subjective --> gen_quality["Generation Quality\nComparisons"]
    subjective --> human_rating["Human Ratings"]
    
    objective --> ceval["C-Eval Benchmark"]
    objective --> nlu["Other NLU Tasks"]
    
    gen_quality --> examples["Examples Directory"]
    human_rating --> arena["LLM Arena\nComparative Evaluation"]
    
    ceval --> results["Performance Metrics\n(Accuracy %)"]
    
    classDef methods fill:#f9f9f9,stroke:#333,stroke-width:1px
    class subjective,objective,gen_quality,human_rating,ceval,nlu,examples,arena,results methods
```

Sources: [README.md:204-231](), [examples/README.md:1-27]()

## C-Eval Benchmark

C-Eval is a comprehensive Chinese evaluation suite designed to test language model capabilities across multiple domains. The benchmark consists of multiple-choice questions spanning 52 different subjects across four main categories.

### Benchmark Structure

```mermaid
flowchart TD
    ceval["C-Eval Benchmark"] --> stem["STEM"]
    ceval --> social["Social Science"]
    ceval --> humanities["Humanities"]
    ceval --> other["Other"]
    
    stem --> stem_subj["Computer Science\nMathematics\nPhysics\nChemistry\nBiology\nEngineering"]
    social --> social_subj["Economics\nPolitics\nEducation\nGeography"]
    humanities --> hum_subj["History\nLiterature\nPhilosophy\nArt\nLaw"]
    other --> other_subj["Medicine\nAccounting\nSports\nEnvironment"]
    
    subgraph "Evaluation Sets"
        dev["Development Set\n(Few-shot Examples)"]
        val["Validation Set"]
        test["Test Set"]
    end
    
    ceval --> dev
    ceval --> val
    ceval --> test
    
    classDef category fill:#f9f9f9,stroke:#333,stroke-width:1px
    class ceval,stem,social,humanities,other,stem_subj,social_subj,hum_subj,other_subj,dev,val,test category
```

Sources: [scripts/ceval/subject_mapping.json:1-262]()

### Evaluation Methodology

The C-Eval evaluation process uses the following steps:

1. **Model Loading**: Load the Chinese-LLaMA or Chinese-Alpaca model.
2. **Prompt Construction**: Create appropriate prompts for the model (zero-shot or few-shot).
3. **Inference**: Generate responses for each question.
4. **Answer Extraction**: Extract the model's predicted answer (A, B, C, or D).
5. **Scoring**: Calculate accuracy scores for each subject and overall.

```mermaid
sequenceDiagram
    participant Data as "C-Eval Dataset"
    participant Evaluator as "Llama_Evaluator"
    participant Model as "Chinese-LLaMA/Alpaca"
    participant Results as "Results Processor"
    
    Data->>Evaluator: Load test questions
    
    alt Few-Shot Evaluation
        Data->>Evaluator: Load development examples
        Evaluator->>Evaluator: Generate few-shot prompt
    end
    
    loop For each question
        Evaluator->>Evaluator: Format question
        Evaluator->>Model: Send formatted prompt
        Model->>Evaluator: Generate response
        
        alt Constrained Decoding
            Evaluator->>Evaluator: Extract answer from logits
        else Regular Decoding
            Evaluator->>Evaluator: Extract answer from text
        end
        
        Evaluator->>Results: Record prediction
    end
    
    Results->>Results: Calculate accuracy by subject
    Results->>Results: Calculate grouped metrics
    Results->>Results: Save results to file
```

Sources: [scripts/ceval/eval.py:13-78](), [scripts/ceval/llama_evaluator.py:12-68]()

## Evaluation Settings

The evaluation system supports multiple testing configurations:

### Decoding Methods

1. **Zero-shot**: Model is provided with just the question and no examples.
2. **Few-shot (k=5)**: Model is given 5 example Q&A pairs before the test question.
3. **Chain-of-Thought (CoT)**: Encourages the model to "think step by step" when answering.

### Technical Parameters

- **Temperature**: Controls randomness in generation (default: 0.2).
- **Constrained Decoding**: Forces the model to output only valid choices (A, B, C, D).
- **Alpaca Prompt Format**: Option to use the instruction prompt format for Alpaca models.

```mermaid
flowchart TD
    subgraph "Evaluator Configuration"
        model["Load Model\nllama_evaluator.py"]
        decode["Decoding Method"]
        params["Generation Parameters"]
    end
    
    decode --> zeroshot["Zero-Shot\n(No Examples)"]
    decode --> fewshot["Few-Shot\n(k=5 Examples)"]
    decode --> cot["Chain-of-Thought\n(Step by Step Reasoning)"]
    
    params --> temp["Temperature\n(Default: 0.2)"]
    params --> constrained["Constrained Decoding\n(Force A,B,C,D Output)"]
    params --> prompt["Alpaca Prompt Format\n(with_prompt=True)"]
    
    model --> eval["Evaluation Loop\neval.py"]
    decode --> eval
    params --> eval
    
    eval --> logit_score["Score via Logits\n(Constrained Mode)"]
    eval --> text_score["Score via Text Extraction\n(Regular Mode)"]
    
    logit_score --> results["Results Calculation"]
    text_score --> results
    
    classDef config fill:#f9f9f9,stroke:#333,stroke-width:1px
    class model,decode,params,zeroshot,fewshot,cot,temp,constrained,prompt,eval,logit_score,text_score,results config
```

Sources: [scripts/ceval/eval.py:80-115](), [scripts/ceval/llama_evaluator.py:45-129]()

## Running Evaluations

To evaluate a model using the C-Eval benchmark, use the `eval.py` script with the following parameters:

```
python scripts/ceval/eval.py \
    --model_path /path/to/model \
    --few_shot True \
    --cot False \
    --ntrain 5 \
    --with_prompt False \
    --constrained_decoding True \
    --temperature 0.2 \
    --output_dir ./ceval_results \
    --do_test False
```

Key parameters:
- `--model_path`: Path to the model to evaluate
- `--few_shot`: Whether to use few-shot examples (True/False)
- `--cot`: Whether to use chain-of-thought reasoning (True/False)
- `--ntrain`: Number of few-shot examples to use
- `--with_prompt`: Whether to use the Alpaca instruction prompt format
- `--constrained_decoding`: Whether to force outputs to be valid choices
- `--do_test`: Whether to evaluate on the test set (vs. validation set)

Sources: [scripts/ceval/eval.py:79-115]()

## Answer Extraction Methods

When evaluating responses, the system extracts answers using two primary methods:

1. **Constrained Decoding**: Directly uses the model's output logits to select between A, B, C, or D.
2. **Text Extraction**: Uses regular expressions to extract the answer from the generated text.

For text extraction, the system uses a series of patterns to find the answer, including:
- Explicit markers like "答案是A" (the answer is A)
- Context clues from the explanation
- Fallback to selecting any A/B/C/D character in the response

Sources: [scripts/ceval/llama_evaluator.py:167-204]()

## Performance Results

The repository provides extensive evaluation results for different model variants on the C-Eval benchmark. Below is a summary of performance on the validation and test sets:

| Model | Valid (zero-shot) | Valid (5-shot) | Test (zero-shot) | Test (5-shot) |
|------------------------|:---------------:|:------------:|:--------------:|:-----------:|
| Chinese-Alpaca-Plus-33B | 46.5 | 46.3 | 44.9 | 43.5 |
| Chinese-Alpaca-33B | 43.3 | 42.6 | 41.6 | 40.4 |
| Chinese-Alpaca-Plus-13B | 43.3 | 42.4 | 41.5 | 39.9 |
| Chinese-Alpaca-Plus-7B | 36.7 | 32.9 | 36.4 | 32.3 |
| Chinese-LLaMA-Plus-33B | 37.4 | 40.0 | 35.7 | 38.3 |
| Chinese-LLaMA-33B | 34.9 | 38.4 | 34.6 | 39.5 |
| Chinese-LLaMA-Plus-13B | 27.3 | 34.0 | 27.8 | 33.3 |
| Chinese-LLaMA-Plus-7B | 27.3 | 28.3 | 26.9 | 28.4 |

Key observations:
- Larger models generally perform better
- Instruction-tuned Alpaca models outperform base LLaMA models
- Plus versions (trained on more data) typically outperform base versions
- Performance on zero-shot and few-shot settings is comparable, with varying results by model

Sources: [README.md:214-227]()

## Subjective Evaluation

In addition to objective benchmarks, the repository also includes subjective evaluation results comparing model quality across different model sizes and variants:

### Generation Quality Comparisons

Various comparison sets in the `examples` directory evaluate model generations across different tasks:

| Comparison Set | Models Compared | Avg. Score |
|----------------|----------------|------------|
| q4_7b-13b | Alpaca-7B vs Alpaca-13B | 7B: 49, 13B: 71 |
| q8_7b-13b-p7b | Alpaca-7B vs Alpaca-13B vs Alpaca-Plus-7B | 7B: 65.3, 13B: 70.9, Plus-7B: 75.3 |
| q8_13b-p7b-p13b | Alpaca-13B vs Alpaca-Plus-7B vs Alpaca-Plus-13B | 13B: 74.3, Plus-7B: 78.2, Plus-13B: 80.8 |
| f16_p7b-p13b-33b | Alpaca-Plus-7B vs Alpaca-Plus-13B vs Alpaca-33B | Plus-7B: 75.3, Plus-13B: 79.4, 33B: 82.0 |

The repository also provides an online model comparison arena where users can interactively compare model outputs and vote on their preferences:
- 📊 Alpaca models online arena: http://llm-arena.ymcui.com/

Sources: [README.md:209-212](), [examples/README.md:1-27]()

## Evaluation Limitations

The README notes some important limitations regarding the evaluation methodology:

1. Comprehensive assessment of large language models remains an ongoing research challenge
2. Different evaluation metrics may yield different results
3. Users are encouraged to evaluate models on their specific tasks of interest
4. No single evaluation method can fully capture model capabilities

Evaluations should be considered in the context of specific use cases, and results should be interpreted cautiously rather than as absolute measures of model quality.

Sources: [README.md:229-231]()

---

# Page: C-Eval Benchmark

# C-Eval Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [SHA256.md](SHA256.md)
- [notebooks/ceval_example_for_chinese_alpaca.ipynb](notebooks/ceval_example_for_chinese_alpaca.ipynb)
- [notebooks/convert_and_quantize_chinese_llama_and_alpaca.ipynb](notebooks/convert_and_quantize_chinese_llama_and_alpaca.ipynb)
- [notebooks/legacy/convert_and_quantize_chinese_alpaca_plus.ipynb](notebooks/legacy/convert_and_quantize_chinese_alpaca_plus.ipynb)
- [notebooks/legacy/convert_and_quantize_chinese_llama.ipynb](notebooks/legacy/convert_and_quantize_chinese_llama.ipynb)
- [pics/screencast.gif](pics/screencast.gif)
- [scripts/ceval/eval.py](scripts/ceval/eval.py)
- [scripts/ceval/evaluator.py](scripts/ceval/evaluator.py)
- [scripts/ceval/llama_evaluator.py](scripts/ceval/llama_evaluator.py)
- [scripts/ceval/subject_mapping.json](scripts/ceval/subject_mapping.json)

</details>



The C-Eval benchmark is an evaluation framework for assessing Chinese language models' performance on multiple-choice questions across various academic and professional subjects. This page documents how C-Eval is implemented and used within the Chinese-LLaMA-Alpaca project to objectively measure model capabilities.

For information about performance comparisons between model variants, see [Performance Comparisons](#4.2).

## Overview and Purpose

C-Eval (Chinese Evaluation suite) contains multiple-choice questions spanning 52 disciplines across four categories: STEM, social sciences, humanities, and others. It provides a standardized way to evaluate Chinese language understanding and reasoning abilities in large language models.

The benchmark can be used in zero-shot settings (direct evaluation without examples) or few-shot settings (providing examples before evaluation), enabling assessment of both instruction-tuned and base language models.

Sources: [scripts/ceval/eval.py](), [README.md:216-232]()

## Benchmark Structure

### Subject Categories

C-Eval organizes its evaluation questions into four broad categories:

```mermaid
graph TD
    Root["C-Eval Subjects"] --> STEM["STEM"]
    Root --> Social["Social Science"]
    Root --> Humanities["Humanities"]
    Root --> Other["Other"]
    
    STEM --> CompSci["Computer Science\n(Network, OS, Architecture, Programming)"]
    STEM --> Science["Natural Sciences\n(Physics, Chemistry, Biology)"]
    STEM --> Math["Mathematics\n(Advanced, Discrete, Probability)"]
    STEM --> Engineering["Engineering\n(Electrical, Metrology)"]
    
    Social --> Economics["Economics\n& Business"]
    Social --> Politics["Political Science\n& Marxism"]
    Social --> Education["Education Science\n& Teacher Qualification"]
    Social --> Geography["Geography\n(High School & Middle School)"]
    
    Humanities --> History["History\n& Chinese History"]
    Humanities --> Philosophy["Philosophy\n& Logic"]
    Humanities --> Law["Law\n& Legal Professional"]
    Humanities --> Literature["Chinese Language\n& Literature"]
    
    Other --> Medicine["Medicine\n(Basic, Clinical, Veterinary)"]
    Other --> Professional["Professional Certifications\n(Accountant, Engineer, Civil Servant)"]
    Other --> Misc["Miscellaneous\n(Sports Science, Plant Protection)"]
```

The complete mapping of subjects to categories is defined in `subject_mapping.json`, which powers the organization and reporting of evaluation results.

Sources: [scripts/ceval/subject_mapping.json]()

### Question Format

Each C-Eval question follows a standard multiple-choice format with four options (A, B, C, D) and one correct answer. The benchmark requires models to select the correct answer for each question, with accuracy as the primary evaluation metric.

Example question format:
```
以下是中国关于计算机网络考试的单项选择题，请选出其中的正确答案。

TCP协议的哪个字段用于识别目标应用程序？
A. 源端口
B. 目标端口
C. 序列号
D. 确认号
答案：
```

Sources: [scripts/ceval/evaluator.py:12-18](), [scripts/ceval/llama_evaluator.py:131-152]()

## Evaluation System Implementation

### Architecture

The C-Eval evaluation system consists of several key components that work together to assess model performance:

```mermaid
flowchart TD
    subgraph "Evaluation Framework"
        direction TB
        EvalScript["eval.py\n(Main Evaluation Script)"]
        BaseEval["evaluator.py\n(Base Evaluator Class)"]
        LlamaEval["llama_evaluator.py\n(LLaMA Implementation)"]
        SubjectMap["subject_mapping.json\n(Subject Definitions)"]
        
        BaseEval --> LlamaEval
        SubjectMap --> EvalScript
        EvalScript --> |uses| LlamaEval
    end
    
    subgraph "Data Components"
        DevData["Development Set\n(Few-shot Examples)"]
        ValData["Validation Set\n(Evaluation Questions)"]
        TestData["Test Set\n(Final Evaluation)"]
    end
    
    subgraph "Model Components"
        Model["LlamaForCausalLM\n(Chinese LLaMA/Alpaca)"]
        Tokenizer["LlamaTokenizer"]
    end
    
    subgraph "Output Files"
        Submission["submission.json\n(Model Answers)"]
        Summary["summary.json\n(Performance Statistics)"]
        CSVs["Subject CSV Files\n(Detailed Results)"]
    end
    
    DevData --> |if few-shot| EvalScript
    ValData --> |if validation| EvalScript 
    TestData --> |if testing| EvalScript
    
    EvalScript --> |initializes| Model
    EvalScript --> |initializes| Tokenizer
    
    EvalScript --> |generates| Submission
    EvalScript --> |generates| Summary
    EvalScript --> |optional| CSVs
```

Sources: [scripts/ceval/eval.py:13-77](), [scripts/ceval/llama_evaluator.py:12-35]()

### Evaluation Process Flow

The evaluation process follows a specific flow from initialization to result reporting:

```mermaid
sequenceDiagram
    participant User
    participant EvalScript as eval.py
    participant Evaluator as llama_evaluator.py
    participant Model as LlamaForCausalLM
    participant Results as Output Files
    
    User->>EvalScript: Run with parameters
    EvalScript->>EvalScript: Parse arguments
    EvalScript->>EvalScript: Load subject_mapping.json
    EvalScript->>Evaluator: Initialize evaluator
    Evaluator->>Model: Load model and tokenizer
    
    loop For each subject
        EvalScript->>EvalScript: Load subject data
        
        alt if few_shot=True
            EvalScript->>Evaluator: Generate few-shot prompt
            Evaluator->>Evaluator: Format examples from dev set
        end
        
        loop For each question
            EvalScript->>Evaluator: eval_subject()
            Evaluator->>Evaluator: format_example()
            
            alt if with_prompt=True
                Evaluator->>Evaluator: Apply Alpaca prompt template
            end
            
            Evaluator->>Model: Generate answer
            
            alt if constrained_decoding=True
                Evaluator->>Evaluator: Score answer tokens directly
            else
                Evaluator->>Evaluator: extract_answer() using regex
            end
            
            Evaluator->>EvalScript: Return accuracy and answers
        end
    end
    
    EvalScript->>EvalScript: Calculate grouped statistics
    EvalScript->>Results: Save submission.json
    EvalScript->>Results: Save summary.json
    EvalScript->>Results: Save CSV files (if enabled)
```

Sources: [scripts/ceval/eval.py:13-78](), [scripts/ceval/llama_evaluator.py:45-129]()

## Key Components

### Base Evaluator

The `Evaluator` class provides the foundation for the evaluation system with these key functions:

- `format_example`: Formats questions with their multiple-choice options
- `generate_few_shot_prompt`: Creates prompts with few-shot examples
- `eval_subject`: Abstract method to evaluate a model on a specific subject
- `normalize_answer`: Standardizes answers for comparison

Sources: [scripts/ceval/evaluator.py:4-47]()

### LLaMA Evaluator

The `Llama_Evaluator` extends the base evaluator specifically for LLaMA-based models:

- Loads models using `transformers` library
- Supports different decoding strategies (constrained, standard)
- Extracts answers from model outputs using various pattern matching techniques
- Handles Alpaca-style prompting with templates

Sources: [scripts/ceval/llama_evaluator.py:12-204]()

### Main Evaluation Script

The `eval.py` script orchestrates the evaluation process:

- Parses command-line arguments to configure the evaluation
- Loads subject mappings and test data
- Initializes the evaluator with the specified model
- Processes results and generates statistics
- Outputs detailed performance breakdowns by subject and category

Sources: [scripts/ceval/eval.py:13-115]()

## Command Line Parameters

The C-Eval evaluation script supports various parameters to customize the evaluation:

| Parameter | Type | Description |
|-----------|------|-------------|
| `--model_path` | string | Path to the model directory |
| `--cot` | boolean | Enable Chain-of-Thought prompting |
| `--few_shot` | boolean | Use few-shot examples (default: True) |
| `--ntrain` | integer | Number of few-shot examples to use (default: 5) |
| `--with_prompt` | boolean | Use Alpaca-style instruction prompt format |
| `--constrained_decoding` | boolean | Use constrained decoding for MC answers |
| `--temperature` | float | Sampling temperature (default: 0.2) |
| `--output_dir` | string | Directory to save results |
| `--do_test` | boolean | Evaluate on test set (default: False, uses validation) |
| `--do_save_csv` | boolean | Save detailed CSV results (default: False) |

Sources: [scripts/ceval/eval.py:80-100]()

## Output Format

### Summary Output

The evaluation produces a `summary.json` file with performance metrics:

```json
{
  "subject1": {
    "score": 75.0,
    "num": 20,
    "correct": 15
  },
  "grouped": {
    "STEM": {
      "score": 65.3,
      "num": 150,
      "correct": 98
    },
    "Social Science": { ... },
    "Humanities": { ... },
    "Other": { ... }
  },
  "All": {
    "score": 62.7,
    "num": 400,
    "correct": 251
  }
}
```

Sources: [scripts/ceval/eval.py:60-77]()

### Submission Output

The evaluation also produces a `submission.json` file with model answers:

```json
{
  "subject1": {
    "0": "A",
    "1": "C",
    "2": "B",
    "..."
  },
  "subject2": {
    "..."
  }
}
```

Sources: [scripts/ceval/eval.py:52]()

## Performance Results

The C-Eval benchmark has been used to evaluate various Chinese-LLaMA and Alpaca models, with key findings in the table below:

| Model | Valid (zero-shot) | Valid (5-shot) | Test (zero-shot) | Test (5-shot) |
|-------|-------------------|----------------|------------------|---------------|
| Chinese-Alpaca-Plus-33B | 46.5% | 46.3% | 44.9% | 43.5% |
| Chinese-Alpaca-33B | 43.3% | 42.6% | 41.6% | 40.4% |
| Chinese-Alpaca-Plus-13B | 43.3% | 42.4% | 41.5% | 39.9% |
| Chinese-Alpaca-Plus-7B | 36.7% | 32.9% | 36.4% | 32.3% |
| Chinese-LLaMA-Plus-33B | 37.4% | 40.0% | 35.7% | 38.3% |
| Chinese-LLaMA-33B | 34.9% | 38.4% | 34.6% | 39.5% |
| Chinese-LLaMA-Plus-13B | 27.3% | 34.0% | 27.8% | 33.3% |
| Chinese-LLaMA-Plus-7B | 27.3% | 28.3% | 26.9% | 28.4% |

Key observations:
- Larger models generally perform better
- Instruction-tuned Alpaca models outperform base LLaMA models in zero-shot scenarios
- Few-shot examples benefit LLaMA models more than Alpaca models
- "Plus" versions (trained with more data) typically outperform base versions

Sources: [README.md:216-228]()

## Example Usage

To evaluate a Chinese-Alpaca model using C-Eval:

1. Ensure you have a merged model (see [Model Merging](#2.2))
2. Run the evaluation script:

```bash
python scripts/ceval/eval.py \
    --model_path /path/to/chinese-alpaca-model \
    --few_shot True \
    --ntrain 5 \
    --with_prompt True \
    --constrained_decoding True \
    --temperature 0.2 \
    --output_dir ./ceval_results
```

3. For zero-shot evaluation:

```bash
python scripts/ceval/eval.py \
    --model_path /path/to/chinese-alpaca-model \
    --few_shot False \
    --with_prompt True \
    --constrained_decoding True \
    --temperature 0.2 \
    --output_dir ./ceval_results_zeroshot
```

Sources: [notebooks/ceval_example_for_chinese_alpaca.ipynb](), [scripts/ceval/eval.py:13-115]()

## Answer Extraction Methods

When `constrained_decoding` is disabled, the evaluator uses several methods to extract answers from model outputs:

1. Regular expression matching for explicit answer patterns
2. Matching the first occurrence of "A", "B", "C", or "D" in the response
3. Matching the content of the response with the option text

The extraction logic is implemented in the `extract_answer` method of `Llama_Evaluator`.

Sources: [scripts/ceval/llama_evaluator.py:167-204]()

## Integration with the Project

C-Eval is an integral part of the Chinese-LLaMA-Alpaca evaluation framework, providing objective measurements of model performance. The benchmark results are reported in the project's technical report and used to compare different model variants.

To view detailed C-Eval results, users can refer to the JSON and CSV output files generated during evaluation, or consult the project's [technical report](https://arxiv.org/abs/2304.08177).

Sources: [README.md:216-232](), [README.md:22]()

---

# Page: Performance Comparisons

# Performance Comparisons

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [SHA256.md](SHA256.md)
- [examples/README.md](examples/README.md)
- [notebooks/gradio_web_demo.ipynb](notebooks/gradio_web_demo.ipynb)
- [pics/banner.png](pics/banner.png)
- [pics/models.png](pics/models.png)
- [pics/screencast.gif](pics/screencast.gif)

</details>



This page provides a comprehensive analysis of performance across different Chinese-LLaMA-Alpaca model variants. It covers both subjective generation quality assessments and objective benchmark evaluations to help users select the most appropriate model for their specific use cases. For information about running specific evaluations, see [C-Eval Benchmark](#4.1).

## Evaluation Methodology

The Chinese-LLaMA-Alpaca project evaluates model performance through two main approaches:

1. **Subjective Generation Quality Assessment**: Models are given identical prompts, and their responses are evaluated based on relevance, coherence, factual accuracy, and helpfulness. This produces comparative scores between different model variants.

2. **Objective Benchmark Evaluation**: Models are tested on standardized benchmarks like C-Eval, which includes multiple-choice questions across various academic subjects, providing quantitative measures of capabilities.

```mermaid
flowchart TD
    subgraph "Performance Evaluation Framework"
        Input["Prompt Input"] --> Processing["Model Processing"]
        Processing --> Output["Model Output"]
        
        subgraph "Evaluation Methods"
            SubjectiveEval["Generation Quality"] --> ExamplesDir["examples/README.md"]
            ObjectiveEval["C-Eval Benchmark"] --> CEvalScript["scripts/evaluation/run_eval.py"]
        end
        
        Output --> SubjectiveEval
        Output --> ObjectiveEval
    end
```

Sources: [README.md:206-212](). [examples/README.md:1-27]()

## Generation Quality Comparisons

The project has conducted extensive comparisons of generation quality between model variants. These comparisons are based on identical prompts across 160-200 samples, with responses scored on a 100-point scale.

### Model Size Impact

Tests consistently show performance improvements with larger models:

| Quantization | Models Compared | Sample Size | Average Scores |
|--------------|-----------------|-------------|----------------|
| 4-bit | Chinese-Alpaca-7B vs 13B | 160 | 49 vs 71 |
| 8-bit | Chinese-Alpaca-7B vs 13B vs Plus-7B | 200 | 65.3 vs 70.9 vs 75.3 |
| 8-bit | Chinese-Alpaca-13B vs Plus-7B vs Plus-13B | 200 | 74.3 vs 78.2 vs 80.8 |
| FP16/8-bit | Chinese-Alpaca-Plus-7B vs Plus-13B vs 33B | 200 | 75.3 vs 79.4 vs 82.0 |

These results demonstrate:
- Larger models (13B vs 7B, 33B vs 13B) consistently produce higher quality outputs
- Plus variants outperform base variants of the same size
- The 33B model achieves the highest overall scores

Sources: [examples/README.md:5-27](), [README.md:206-212]()

### Model Variant Comparison

The project offers multiple variants for each model size:

```mermaid
flowchart TD
    subgraph "Model Hierarchy and Performance Relationship"
        OrigLLaMA["Original LLaMA"] --> ChLLaMA["Chinese-LLaMA (Base)"]
        OrigLLaMA --> ChLLaMAPlus["Chinese-LLaMA-Plus (120GB Data)"]
        
        ChLLaMA --> ChAlpaca["Chinese-Alpaca (Base)"]
        ChLLaMAPlus --> ChAlpacaPlus["Chinese-Alpaca-Plus (Short Responses)"]
        ChLLaMAPlus --> ChAlpacaPro["Chinese-Alpaca-Pro (Long Responses)"]
        
        subgraph "Size Performance Impact"
            Param7B["7B Parameters (~65 Score)"]
            Param13B["13B Parameters (~75 Score)"]
            Param33B["33B Parameters (~82 Score)"]
        end
        
        ChLLaMA -.-> MergePT["merge_llama_with_chinese_lora.py"]
        ChLLaMAPlus -.-> MergePT
        ChAlpaca -.-> MergePT
        ChAlpacaPlus -.-> MergePT
        ChAlpacaPro -.-> MergePT
    end
```

Key performance differences between variants:

- **Base vs Plus**: Plus variants (trained on 120GB vs 20GB data) show significant improvements in generation quality and comprehension abilities.
- **Alpaca vs LLaMA**: Instruction-tuned Alpaca models perform better for dialogue and instruction following, while LLaMA models are better for text continuation.
- **Plus vs Pro**: Pro variants are optimized for longer, more detailed responses compared to Plus variants.

Sources: [README.md:86-87](), [README.md:117-125](), [README.md:93-108]()

### Quantization Impact

Quantization affects both model size and performance:

| Original Model (FP16) | 8-bit Quantized | 4-bit Quantized |
|----------------------|-----------------|-----------------|
| 7B: 13 GB | 7.8 GB (~3-5% perf. loss) | 3.9 GB (~10-15% perf. loss) |
| 13B: 24 GB | 14.9 GB (~3-5% perf. loss) | 7.8 GB (~10-15% perf. loss) |
| 33B: 60 GB | 32.4 GB (~3-5% perf. loss) | 17.2 GB (~10-15% perf. loss) |

The performance comparisons in the examples directory show quantization impacts on different model variants, with 4-bit quantization showing more significant performance degradation than 8-bit.

Sources: [README.md:176-182](), [examples/README.md:5-27]()

## Objective Benchmark Results

### C-Eval Performance

The Chinese-LLaMA-Alpaca models have been evaluated on C-Eval, a comprehensive Chinese evaluation dataset containing 12.3K multiple-choice questions across 52 subjects.

| Model | Valid (zero-shot) | Valid (5-shot) | Test (zero-shot) | Test (5-shot) |
|-------|-------------------|----------------|------------------|---------------|
| Chinese-Alpaca-Plus-33B | 46.5 | 46.3 | 44.9 | 43.5 |
| Chinese-Alpaca-33B | 43.3 | 42.6 | 41.6 | 40.4 |
| Chinese-Alpaca-Plus-13B | 43.3 | 42.4 | 41.5 | 39.9 |
| Chinese-Alpaca-Plus-7B | 36.7 | 32.9 | 36.4 | 32.3 |
| Chinese-LLaMA-Plus-33B | 37.4 | 40.0 | 35.7 | 38.3 |
| Chinese-LLaMA-33B | 34.9 | 38.4 | 34.6 | 39.5 |
| Chinese-LLaMA-Plus-13B | 27.3 | 34.0 | 27.8 | 33.3 |
| Chinese-LLaMA-Plus-7B | 27.3 | 28.3 | 26.9 | 28.4 |

Key observations:
- Alpaca models generally outperform their LLaMA counterparts on C-Eval zero-shot tasks
- For Alpaca models, zero-shot performance often exceeds few-shot
- For LLaMA models, few-shot performance typically exceeds zero-shot
- Plus variants generally outperform base variants
- Larger models consistently perform better

Sources: [README.md:214-236]()

## Performance Factors Analysis

```mermaid
flowchart LR
    subgraph "Performance Factors"
        PerfFactor["Model Performance Factors"] --> ModelSize["Model Size"]
        PerfFactor --> TrainData["Training Data"]
        PerfFactor --> ModelArch["Model Architecture"]
        PerfFactor --> TokenVocab["Tokenization"]
        
        ModelSize --> Size7B["7B: Lower Performance"]
        ModelSize --> Size13B["13B: Medium Performance"]
        ModelSize --> Size33B["33B: Higher Performance"]
        
        TrainData --> PTData["Pre-training: 20GB vs 120GB"]
        TrainData --> FTData["Fine-tuning: 2M-4.3M Instructions"]
        
        ModelArch --> LLaMAArch["LLaMA: Base Model"]
        ModelArch --> AlpacaArch["Alpaca: Instruction-tuned"]
        ModelArch --> AlpacaProArch["Alpaca-Pro: Long-form Optimized"]
        
        TokenVocab --> VocabSize["Expanded Chinese Vocabulary"]
        TokenVocab --> TokenEff["Improved Tokenization Efficiency"]
    end
```

### Key Performance Determinants

1. **Model Size**:
   - Larger parameter counts consistently yield better performance
   - Performance gains: 7B → 13B (~8-10%), 13B → 33B (~5-7%)

2. **Training Data**:
   - Plus variants (120GB pre-training data) vs Base variants (20GB)
   - Performance improvement: ~10% in generation quality, ~3-6% in C-Eval

3. **Model Architecture**:
   - LLaMA: Better for text continuation
   - Alpaca: Better for instruction following and dialogue
   - Alpaca-Pro: Optimized for longer, more detailed responses

4. **Tokenization**:
   - Expanded Chinese vocabulary (49,953 tokens for LLaMA, 49,954 for Alpaca)
   - Improved encoding/decoding efficiency for Chinese text

5. **Quantization Level**:
   - 8-bit: ~3-5% performance degradation
   - 4-bit: ~10-15% performance degradation

Sources: [README.md:93-108](), [README.md:176-182](), [README.md:214-236]()

## Model Selection Recommendations

Based on comprehensive performance evaluations, here are recommendations for different use cases:

1. **Best Overall Performance**:
   - Chinese-Alpaca-Pro-33B or Chinese-Alpaca-Plus-33B
   - Highest scores on both subjective and objective evaluations

2. **Balanced Performance and Efficiency**:
   - Chinese-Alpaca-Pro-13B or Chinese-Alpaca-Plus-13B
   - Good balance between performance and resource requirements

3. **Resource-Constrained Environments**:
   - Chinese-Alpaca-Plus-7B (8-bit or 4-bit quantized)
   - Reasonable performance with minimal resource requirements

4. **Task-Specific Recommendations**:
   - Text Continuation: Chinese-LLaMA models
   - Instruction Following: Chinese-Alpaca models
   - Long-Form Responses: Chinese-Alpaca-Pro variants
   - Factual Question Answering: Larger models (13B/33B) with Plus/Pro variants

5. **Deployment Considerations**:
   - For CPU deployment: 4-bit quantized models recommended
   - For GPU with limited VRAM: 8-bit quantized models recommended
   - For maximum performance: FP16 models (requires sufficient GPU memory)

Sources: [README.md:93-108](), [README.md:117-125](), [README.md:188-202]()

## Notes on Evaluation Limitations

When interpreting these performance comparisons, keep in mind:

1. Generation quality evaluations are inherently subjective and influenced by the specific prompts and evaluation criteria.
2. Performance can vary significantly across different tasks and domains.
3. The C-Eval benchmark focuses on academic knowledge and may not fully represent performance in real-world applications.
4. Response generation has randomness influenced by decoding parameters and random seeds.
5. Models may exhibit different behavior when deployed with different frameworks (transformers, llama.cpp, etc.).

The project recommends testing models on your specific tasks and domains to determine which variant works best for your application.

Sources: [README.md:209-215](), [README.md:227-231]()

---

# Page: Integrations

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [SHA256.md](SHA256.md)
- [notebooks/gradio_web_demo.ipynb](notebooks/gradio_web_demo.ipynb)
- [pics/banner.png](pics/banner.png)
- [pics/models.png](pics/models.png)
- [pics/screencast.gif](pics/screencast.gif)
- [scripts/langchain/langchain_sum.py](scripts/langchain/langchain_sum.py)
- [scripts/merge_tokenizer/merge_tokenizers.py](scripts/merge_tokenizer/merge_tokenizers.py)
- [scripts/openai_server_demo/README.md](scripts/openai_server_demo/README.md)

</details>



This page documents the various ways to integrate Chinese-LLaMA-Alpaca models with external frameworks, tools, and applications. We cover supported integration methods to help you incorporate these models into your applications, from simple command-line inference to web interfaces and API integrations.

For information about running inference directly with the models, see [Inference Methods](#2.3).

## Integration Options Overview

Chinese-LLaMA-Alpaca models support integration with several popular frameworks and tools, enabling various deployment scenarios from local applications to web services.

```mermaid
flowchart TD
    subgraph "Chinese-LLaMA-Alpaca Models"
        llama["Chinese-LLaMA Base Models"]
        alpaca["Chinese-Alpaca Instruction Models"]
    end

    subgraph "Integration Frameworks"
        lc["LangChain"]
        llcpp["llama.cpp"]
        tgwui["text-generation-webui"]
        openai["OpenAI API Server"]
        gradio["Gradio Web UI"]
        llamachat["LlamaChat (macOS)"]
    end

    llama --> llcpp
    llama --> tgwui
    llama --> llamachat
    
    alpaca --> lc
    alpaca --> llcpp
    alpaca --> tgwui
    alpaca --> openai
    alpaca --> gradio
    alpaca --> llamachat

    subgraph "Applications"
        summ["Text Summarization"]
        qa["Document QA"]
        chat["Chat Interfaces"]
        api["External API Clients"]
    end

    lc --> summ
    lc --> qa
    tgwui --> chat
    gradio --> chat
    openai --> api
    llamachat --> chat
    llcpp --> chat
```

Sources: [README.md:194-202](). [README_EN.md:197-207]().

## Features and Compatibility Matrix

The following table summarizes features supported by each integration method:

| Integration Method | CPU Support | GPU Support | Quantization | UI | Streaming | Multi-turn Chat | Document QA |
|-------------------|------------|------------|--------------|-------|-----------|----------------|-------------|
| LangChain | ✓ | ✓ | ✓ | ❌ | ❌ | ✓ | ✓ |
| llama.cpp | ✓ | ✓ | ✓ | ❌ | ✓ | ✓ | ❌ |
| text-generation-webui | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ❌ |
| OpenAI API Server | ✓ | ✓ | ✓ | ❌ | ❌ | ✓ | ❌ |
| Gradio Web UI | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ❌ |
| LlamaChat | ✓ | ❌ | ✓ | ✓ | ✓ | ✓ | ❌ |

Sources: [README.md:190-202](), [README_EN.md:197-207]().

## 5.1 LangChain Integration

[LangChain](https://github.com/hwchase17/langchain) is a framework for developing applications powered by language models. Chinese-Alpaca models can be integrated with LangChain to build various applications like question answering, document summarization, and chat interfaces.

```mermaid
flowchart TD
    subgraph "Model Setup"
        alpaca["Chinese-Alpaca Model"]
        hfpipe["HuggingFacePipeline"]
    end

    subgraph "LangChain Components"
        chains["LangChain Chains"]
        docs["Document Loaders"]
        splits["Text Splitters"]
        prompts["Prompt Templates"]
    end

    subgraph "Applications"
        summ["Summarization Chain"]
        qa["Question Answering Chain"]
        pgpt["privateGPT"]
    end

    alpaca --> hfpipe
    hfpipe --> chains
    docs --> splits
    splits --> chains
    prompts --> chains
    
    chains --> summ
    chains --> qa
    chains --> pgpt
```

Sources: [scripts/langchain/langchain_sum.py:1-70](), [README.md:196-197]().

### Setting Up LangChain with Chinese-Alpaca

To use Chinese-Alpaca models with LangChain, you need to create a `HuggingFacePipeline` that wraps your model. This example shows how to set up the pipeline:

```python
from langchain import HuggingFacePipeline
import torch

# Load model using HuggingFacePipeline
model = HuggingFacePipeline.from_model_id(
    model_id="/path/to/chinese-alpaca-model",
    task="text-generation",
    model_kwargs={
        "torch_dtype": torch.float16,
        "low_cpu_mem_usage": True,
        "temperature": 0.2,
        "max_length": 1000,
        "device_map": "auto",
        "repetition_penalty": 1.1
    }
)
```

Sources: [scripts/langchain/langchain_sum.py:38-59]().

### Document Summarization Example

The following example demonstrates how to use Chinese-Alpaca with LangChain for document summarization:

```mermaid
flowchart LR
    doc["Document"] --> splits["Text Splitter"]
    splits --> chunks["Text Chunks"]
    chunks --> chain["Summarization Chain"]
    
    subgraph "Prompt Templates"
        prompt["Initial Prompt"]
        refine["Refine Prompt"]
    end
    
    prompt --> chain
    refine --> chain
    chain --> summary["Final Summary"]
```

Sources: [scripts/langchain/langchain_sum.py:16-70]().

The summarization process uses a text splitter to break documents into manageable chunks. Depending on the chain type, LangChain will process these chunks differently:

1. **Stuff Chain**: Combines all chunks into a single prompt
2. **Refine Chain**: Processes chunks sequentially, refining the summary with each new chunk

For Chinese text summarization, custom prompt templates are defined to get better results:

```python
prompt_template = ("Below is an instruction that describes a task. "
                   "Write a response that appropriately completes the request.\n\n"
                   "### Instruction:\n请为以下文字写一段摘要:\n{text}\n\n### Response: ")

refine_template = (
    "Below is an instruction that describes a task."
    "Write a response that appropriately completes the request.\n\n"
    "### Instruction:\n"
    "已有一段摘要：{existing_answer}\n"
    "现在还有一些文字，（如果有需要）你可以根据它们完善现有的摘要。"
    "\n{text}\n\n"
    "如果这段文字没有用，返回原来的摘要即可。请你生成一个最终的摘要。"
    "\n\n### Response: "
)
```

Sources: [scripts/langchain/langchain_sum.py:20-34]().

### privateGPT for Multi-Document QA

LangChain can also be used with Chinese-Alpaca models to build a [privateGPT](https://github.com/imartinez/privateGPT) setup for question answering across multiple documents. This enables users to query document collections in Chinese while keeping all processing local.

Key components for setting up privateGPT with Chinese-Alpaca include:

1. Document loading and chunking
2. Embedding generation (for semantic search)
3. Vector database for storing document embeddings
4. QA chain using the Chinese-Alpaca model

Sources: [README.md:198](), [README_EN.md:205]().

## 5.2 llama.cpp Integration

[llama.cpp](https://github.com/ggerganov/llama.cpp) is a C++ implementation of the LLaMA model, optimized for CPU inference and quantization. It provides an efficient way to run Chinese-LLaMA and Chinese-Alpaca models on consumer hardware.

```mermaid
flowchart TD
    subgraph "Model Preparation"
        merge["Merge LoRA with base model"]
        convert["Convert to GGUF format"]
        quantize["Quantize model (4-bit/8-bit)"]
    end

    subgraph "llama.cpp Usage"
        cli["Command Line Interface"]
        server["Server Mode"]
        subgraph "Parameters"
            ctx["Context Window"]
            temp["Temperature"]
            top_p["Top-P Sampling"]
            top_k["Top-K Sampling"]
            repeat["Repeat Penalty"]
        end
    end

    merge --> convert
    convert --> quantize
    quantize --> cli
    quantize --> server
    
    ctx --> cli
    temp --> cli
    top_p --> cli
    top_k --> cli
    repeat --> cli
```

Sources: [README.md:192-193](), [README_EN.md:200-201]().

### Model Quantization with llama.cpp

llama.cpp supports quantizing models to reduce memory requirements while maintaining reasonable performance. Quantization options include:

- 4-bit quantization (best for limited RAM)
- 8-bit quantization (balance between performance and memory)
- No quantization (FP16, best performance but highest memory usage)

The following table shows approximate memory requirements for different model sizes and quantization levels:

| Model Size | FP16 (Original) | 8-bit | 4-bit |
|------------|-----------------|-------|-------|
| 7B         | 13 GB           | 7.8 GB | 3.9 GB |
| 13B        | 24 GB           | 14.9 GB | 7.8 GB |
| 33B        | 60 GB           | 32.4 GB | 17.2 GB |

Sources: [README.md:176-183](), [README_EN.md:184-191]().

### Using Chinese-LLaMA/Alpaca with llama.cpp

llama.cpp provides different parameters for Chinese-LLaMA and Chinese-Alpaca models:

1. **Chinese-LLaMA (Base Model)**:
   - Use `-p` parameter to specify context for text completion
   
2. **Chinese-Alpaca (Instruction Model)**:
   - Use `-ins` parameter to enable instruction/chat mode
   - Follows the Alpaca instruction format automatically

Example command for running Chinese-Alpaca:

```bash
./main -m chinese-alpaca-7b-q4.gguf -ins -c 2048 -n -1 --temp 0.7 --repeat_penalty 1.1
```

Sources: [README.md:102-104](), [README_EN.md:104-106]().

## OpenAI API Server Integration

Chinese-LLaMA-Alpaca can be exposed through an OpenAI-compatible API server, allowing applications designed for OpenAI's API to work with these models.

```mermaid
flowchart TD
    subgraph "Server Components"
        server["OpenAI API Server (FastAPI)"]
        completion["/v1/completions Endpoint"]
        chat["/v1/chat/completions Endpoint"]
        embed["/v1/embeddings Endpoint"]
    end

    subgraph "Models"
        base["Chinese-LLaMA/Alpaca Model"]
        tokenizer["Tokenizer"]
    end
    
    subgraph "Clients"
        webapps["Web Applications"]
        langchain["LangChain Apps"]
        python["Python Scripts"]
        curl["cURL Requests"]
    end
    
    base --> server
    tokenizer --> server
    server --> completion
    server --> chat
    server --> embed
    
    completion --> webapps
    chat --> webapps
    embed --> langchain
    completion --> python
    chat --> python
    completion --> curl
    chat --> curl
```

Sources: [scripts/openai_server_demo/README.md:1-284](), [README.md:199]().

### Starting the API Server

The OpenAI-compatible API server is implemented using FastAPI and can be started with the following command:

```bash
python scripts/openai_server_demo/openai_api_server.py --base_model /path/to/base_model --lora_model /path/to/lora_model --gpus 0,1
```

Key parameters:
- `--base_model`: Path to the HF-format base model
- `--lora_model`: Path to the Chinese-Alpaca LoRA weights
- `--gpus`: GPU devices to use (comma-separated)
- `--load_in_8bit`: Enable 8-bit quantization to reduce memory usage

Sources: [scripts/openai_server_demo/README.md:14-32]().

### API Endpoints

The server provides the following OpenAI-compatible endpoints:

1. **Text Completion** (`/v1/completions`):
   - Generates text completions based on a prompt
   - Works best with Chinese-Alpaca models
   - Supports parameters like temperature, max_tokens, top_p, etc.

2. **Chat Completion** (`/v1/chat/completions`):
   - Handles multi-turn conversations
   - Format follows OpenAI's chat API format with roles
   - Maintains conversation history

3. **Text Embeddings** (`/v1/embeddings`):
   - Generates vector embeddings for text
   - Useful for semantic search, clustering, etc.
   - Vector size matches model's hidden dimensions (e.g., 4096 for 7B models)

Sources: [scripts/openai_server_demo/README.md:33-280]().

## Gradio Web Interface

A Gradio-based web demo is provided for easy interaction with Chinese-Alpaca models through a graphical interface.

```mermaid
flowchart TD
    subgraph "Components"
        model["Chinese-Alpaca Model"]
        tokenizer["Tokenizer"]
        gradio["Gradio Web Server"]
        ui["Web Interface"]
    end
    
    subgraph "Features"
        chat["Multi-turn Chat"]
        params["Generation Parameters"]
        history["Chat History"]
    end
    
    model --> gradio
    tokenizer --> gradio
    gradio --> ui
    
    ui --> chat
    ui --> params
    ui --> history
```

Sources: [notebooks/gradio_web_demo.ipynb:1-153](), [README.md:198]().

### Running the Gradio Demo

You can run the Gradio web interface using the provided script:

```bash
python scripts/inference/gradio_demo.py --base_model /path/to/base_model --lora_model /path/to/lora_model
```

The interface can also be run in Google Colab using the provided notebook.

Sources: [notebooks/gradio_web_demo.ipynb:112-133](), [README.md:199]().

## Other Integration Options

### text-generation-webui

[text-generation-webui](https://github.com/oobabooga/text-generation-webui) provides a feature-rich web interface for text generation models, offering more advanced features than the basic Gradio demo.

Key features when using Chinese-Alpaca with text-generation-webui:
- Character-based chat interfaces
- Parameter fine-tuning during generation
- Model switching
- Various sampling methods
- CPU mode with `--cpu` parameter

Sources: [README.md:194](), [README_EN.md:202]().

### LlamaChat (macOS)

[LlamaChat](https://github.com/alexrozanski/LlamaChat) is a native macOS application that provides a graphical interface for interacting with LLaMA-based models.

When loading models:
- For Chinese-LLaMA: Select "LLaMA" when loading the model
- For Chinese-Alpaca: Select "Alpaca" when loading the model

This option is particularly useful for macOS users looking for a native application experience without GPU requirements.

Sources: [README.md:195](), [README_EN.md:203]().

## Integration Considerations

When integrating Chinese-LLaMA-Alpaca models, keep these considerations in mind:

1. **Model Selection**:
   - Use Chinese-Alpaca for instruction following and chat applications
   - Use Chinese-LLaMA for text completion tasks
   - Pro versions of Alpaca models provide longer, more detailed responses
   - Plus versions are trained on more data and generally perform better

2. **Hardware Requirements**:
   - Consider quantized models (4-bit or 8-bit) for limited hardware
   - CPU-only deployments work best with smaller models (7B) and quantization
   - For GPU deployments, memory requirements vary by model size

3. **Input Templates**:
   - Chinese-Alpaca requires specific instruction templates
   - Most integration methods handle this automatically
   - When using raw API calls, ensure proper template formatting

4. **Token Limitations**:
   - Be aware of context window limitations (default is 2048 tokens)
   - Long documents may need to be chunked for processing

Sources: [README.md:92-112](), [README_EN.md:93-113]().

---

# Page: LangChain Integration

# LangChain Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SHA256.md](SHA256.md)
- [pics/screencast.gif](pics/screencast.gif)
- [scripts/langchain/langchain_qa.py](scripts/langchain/langchain_qa.py)
- [scripts/langchain/langchain_sum.py](scripts/langchain/langchain_sum.py)
- [scripts/merge_llama_with_chinese_lora_low_mem.py](scripts/merge_llama_with_chinese_lora_low_mem.py)
- [scripts/merge_tokenizer/merge_tokenizers.py](scripts/merge_tokenizer/merge_tokenizers.py)
- [scripts/openai_server_demo/README.md](scripts/openai_server_demo/README.md)

</details>



This page provides documentation on integrating Chinese-LLaMA-Alpaca models with LangChain, a framework for building applications with language models. It covers how to implement question-answering over documents and text summarization using the Chinese-Alpaca models.

For information about OpenAI-compatible API deployment, see [API Deployment](#2.3.3).

## Overview

LangChain is a framework designed to simplify development of applications using large language models. The Chinese-LLaMA-Alpaca project provides scripts that demonstrate how to leverage these models with LangChain components for practical applications such as document-based question answering and text summarization.

### System Architecture

**LangChain Integration Architecture**

```mermaid
graph TD
    A["Chinese-Alpaca Models"] --> B["HuggingFacePipeline"]
    B --> C["LangChain Framework"]
    C --> D["RetrievalQA System"]
    C --> E["Summarization System"]
    F["Document Loader"] --> G["Text Splitter"]
    G --> H["Vector Store (FAISS)"]
    H --> D
    G --> E
```

Sources: [scripts/langchain/langchain_qa.py:1-116](), [scripts/langchain/langchain_sum.py:1-71](), [README.md:196-197]()

## Model Selection

For LangChain integration, it's recommended to use the Chinese-Alpaca models rather than the Chinese-LLaMA models. Alpaca models are fine-tuned for instruction following, making them more suitable for tasks like question-answering and summarization.

According to the project documentation:

> For LangChain integration, it's recommended to use the Chinese-Alpaca models rather than the Chinese-LLaMA models. The Alpaca models have been fine-tuned on instruction data.

The Pro version of Alpaca models is especially recommended as it provides more detailed responses, while the Plus series offers shorter responses.

Sources: [README.md:106-107](), [README.md:116-117]()

## Question-Answering with LangChain

The project provides `langchain_qa.py` for implementing a document-based question-answering system. This system loads documents, embeds their content, and retrieves relevant information to answer user queries.

**Question-Answering Workflow**

```mermaid
sequenceDiagram
    participant "User" as U
    participant "TextLoader" as TL
    participant "RecursiveCharacterTextSplitter" as TS
    participant "HuggingFaceEmbeddings" as HE
    participant "FAISS" as F
    participant "RetrievalQA" as RQA
    participant "HuggingFacePipeline" as HP
    participant "Chinese-Alpaca-Model" as AM

    U->>TL: "Load document"
    TL->>TS: "Split into chunks"
    TS->>HE: "Embed chunks"
    HE->>F: "Store embeddings"
    U->>RQA: "Ask question"
    RQA->>F: "Query relevant chunks"
    F->>RQA: "Return relevant chunks"
    RQA->>HP: "Process with prompt template"
    HP->>AM: "Generate response"
    AM->>HP: "Return response"
    HP->>RQA: "Format response"
    RQA->>U: "Display answer"
```

Sources: [scripts/langchain/langchain_qa.py:56-115]()

### Usage

Command line arguments for `langchain_qa.py`:

| Argument | Description | Required |
|----------|-------------|----------|
| `--file_path` | Path to document file | Yes |
| `--embedding_path` | Path to embedding model | Yes |
| `--model_path` | Path to Chinese-Alpaca model | Yes |
| `--gpus` | GPU devices to use (comma-separated) | No (default: "0") |
| `--chain_type` | Chain type: "stuff" or "refine" | No (default: "refine") |

Example:

```bash
python scripts/langchain/langchain_qa.py --file_path document.txt --embedding_path embedding_model_path --model_path chinese_alpaca_model_path --chain_type refine
```

Sources: [scripts/langchain/langchain_qa.py:1-9]()

## Text Summarization with LangChain

The project provides `langchain_sum.py` for implementing a text summarization system. This script processes documents and generates concise summaries using the Chinese-Alpaca models.

**Summarization Workflow**

```mermaid
sequenceDiagram
    participant "User" as U
    participant "RecursiveCharacterTextSplitter" as TS
    participant "SummarizeChain" as SC
    participant "HuggingFacePipeline" as HP
    participant "Chinese-Alpaca-Model" as AM

    U->>TS: "Load and split document"
    
    alt Chain Type: stuff
        TS->>SC: "Create document objects"
        SC->>HP: "Send all chunks at once"
        HP->>AM: "Generate summary"
        AM->>HP: "Return summary"
    else Chain Type: refine
        TS->>SC: "Create document objects"
        SC->>HP: "Send first chunk"
        HP->>AM: "Generate initial summary"
        AM->>HP: "Return initial summary"
        loop For remaining chunks
            SC->>HP: "Send chunk and current summary"
            HP->>AM: "Refine summary"
            AM->>HP: "Return refined summary"
        end
    end
    
    HP->>SC: "Format final summary"
    SC->>U: "Display summary"
```

Sources: [scripts/langchain/langchain_sum.py:37-70]()

### Usage

Command line arguments for `langchain_sum.py`:

| Argument | Description | Required |
|----------|-------------|----------|
| `--file_path` | Path to document file | Yes |
| `--model_path` | Path to Chinese-Alpaca model | Yes |
| `--gpus` | GPU devices to use (comma-separated) | No (default: "0") |
| `--chain_type` | Chain type: "stuff" or "refine" | No (default: "refine") |

Example:

```bash
python scripts/langchain/langchain_sum.py --file_path document.txt --model_path chinese_alpaca_model_path --chain_type refine
```

Sources: [scripts/langchain/langchain_sum.py:1-9]()

## Key Components

### Prompt Templates

Both integration scripts use specialized prompt templates optimized for Chinese-Alpaca models:

#### Question-Answering Prompts

For the question-answering task with "stuff" chain type:

```
Below is an instruction that describes a task.
Write a response that appropriately completes the request.

### Instruction:
{context}
{question}

### Response:
```

For "refine" chain type, an initial template and a refinement template are used:

Initial template:
```
Below is an instruction that describes a task.
Write a response that appropriately completes the request.

### Instruction:
以下为背景知识：
{context_str}
请根据以上背景知识, 回答这个问题：{question}。

### Response:
```

Refinement template:
```
Below is an instruction that describes a task.
Write a response that appropriately completes the request.

### Instruction:
这是原始问题: {question}
已有的回答: {existing_answer}
现在还有一些文字，（如果有需要）你可以根据它们完善现有的回答。

{context_str}

请根据新的文段，进一步完善你的回答。

### Response:
```

Sources: [scripts/langchain/langchain_qa.py:25-53]()

#### Summarization Prompts

For summarization with "stuff" chain type:

```
Below is an instruction that describes a task.
Write a response that appropriately completes the request.

### Instruction:
请为以下文字写一段摘要:
{text}

### Response:
```

For "refine" chain type, a refinement template is used:

```
Below is an instruction that describes a task.
Write a response that appropriately completes the request.

### Instruction:
已有一段摘要：{existing_answer}
现在还有一些文字，（如果有需要）你可以根据它们完善现有的摘要。

{text}

如果这段文字没有用，返回原来的摘要即可。请你生成一个最终的摘要。

### Response:
```

Sources: [scripts/langchain/langchain_sum.py:20-34]()

### Chain Types

Both scripts support two chain types:

1. **stuff**: Combines all relevant documents into a single prompt. Simpler but limited by context length.
2. **refine**: Processes documents sequentially, refining the answer iteratively. Can handle more documents but may lose context over many refinements.

Sources: [scripts/langchain/langchain_qa.py:85-109](), [scripts/langchain/langchain_sum.py:66-69]()

### Core LangChain Components

The integration utilizes several key LangChain components:

1. **HuggingFacePipeline**: Interfaces with the Chinese-Alpaca model:
   ```python
   model = HuggingFacePipeline.from_model_id(
       model_id=model_path,
       task="text-generation",
       model_kwargs={
           "torch_dtype": load_type,
           "low_cpu_mem_usage": True,
           "temperature": 0.2,
           "max_length": 1000,
           "device_map": "auto",
           "repetition_penalty": 1.1
       }
   )
   ```

2. **RecursiveCharacterTextSplitter**: Splits documents into manageable chunks:
   ```python
   text_splitter = RecursiveCharacterTextSplitter(
       chunk_size=600, chunk_overlap=100)
   ```

3. **HuggingFaceEmbeddings**: Generates embeddings for document chunks:
   ```python
   embeddings = HuggingFaceEmbeddings(model_name=embedding_path)
   ```

4. **FAISS**: Vector store for efficient similarity search:
   ```python
   docsearch = FAISS.from_documents(texts, embeddings)
   ```

5. **RetrievalQA/SummarizeChain**: High-level chains that orchestrate the components:
   ```python
   qa = RetrievalQA.from_chain_type(
       llm=model,
       chain_type="refine",
       retriever=docsearch.as_retriever(search_kwargs={"k": 1}),
       chain_type_kwargs=chain_type_kwargs)
   ```

Sources: [scripts/langchain/langchain_qa.py:16-83](), [scripts/langchain/langchain_sum.py:14-59]()

## Performance Considerations

The performance of LangChain integration depends on several factors:

1. **Model size and variant**: Larger models (13B/33B) generally provide better results than smaller ones (7B). The Pro series models tend to generate more detailed responses.

2. **Chunk size and overlap**: The default setting uses 600-token chunks with 100-token overlap. Increasing chunk size provides more context but requires more memory.

3. **Embedding model quality**: For question-answering, the quality of the embedding model significantly impacts retrieval performance.

4. **Chain type**: "refine" chain processes documents sequentially and can handle longer texts, while "stuff" chain is simpler but limited by context length.

5. **Hardware resources**: GPU memory requirements increase with model size. For 33B models, multiple high-memory GPUs may be required.

Sources: [README.md:116-108]()

---

# Page: llama.cpp Integration

# llama.cpp Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [SHA256.md](SHA256.md)
- [notebooks/ceval_example_for_chinese_alpaca.ipynb](notebooks/ceval_example_for_chinese_alpaca.ipynb)
- [notebooks/convert_and_quantize_chinese_llama_and_alpaca.ipynb](notebooks/convert_and_quantize_chinese_llama_and_alpaca.ipynb)
- [notebooks/gradio_web_demo.ipynb](notebooks/gradio_web_demo.ipynb)
- [notebooks/legacy/convert_and_quantize_chinese_alpaca_plus.ipynb](notebooks/legacy/convert_and_quantize_chinese_alpaca_plus.ipynb)
- [notebooks/legacy/convert_and_quantize_chinese_llama.ipynb](notebooks/legacy/convert_and_quantize_chinese_llama.ipynb)
- [pics/banner.png](pics/banner.png)
- [pics/models.png](pics/models.png)
- [pics/screencast.gif](pics/screencast.gif)

</details>



This wiki page explains how to use llama.cpp with Chinese-LLaMA and Chinese-Alpaca models for efficient quantization and deployment on consumer hardware. llama.cpp enables running these models on CPUs and GPUs, even on machines with limited resources, making it possible to experience large language models without specialized hardware.

For information about other deployment methods like using transformers or text-generation-webui, please refer to the [Inference Methods](#2.3) page.

Sources: [README.md:192-193]()

## Overview of llama.cpp

llama.cpp is a C/C++ implementation of Meta's LLaMA model that provides:
- Efficient model quantization to dramatically reduce memory requirements
- Fast inference on CPUs and GPUs
- Support for extended context lengths (up to 8K tokens without model modification)
- Cross-platform compatibility (Linux, macOS, Windows)

The diagram below illustrates the workflow from original model to deployment using llama.cpp:

```mermaid
flowchart TD
    A["Original LLaMA Model"] --> |"Merge with"| B["Chinese-LLaMA LoRA"]
    A --> |"Merge with"| C["Chinese-Alpaca LoRA"]
    
    B --> D["Merged Chinese-LLaMA Model"]
    C --> E["Merged Chinese-Alpaca Model"]
    
    D -->|"convert.py"| F["GGML Format"]
    E -->|"convert.py"| G["GGML Format"]
    
    F -->|"quantize"| H["Quantized Model (4-bit/8-bit)"]
    G -->|"quantize"| I["Quantized Model (4-bit/8-bit)"]
    
    H --> J["llama.cpp Inference (-p flag)"]
    I --> K["llama.cpp Inference (-ins flag)"]
```

Sources: [README.md:192-193](), [README_EN.md:200-202]()

## Model Quantization

After [merging LoRA weights with the original LLaMA model](#2.2), you must convert the model to a format compatible with llama.cpp and then quantize it to reduce its size.

The table below shows the size reduction achieved through quantization:

| Model Size | Original (FP16) | Quantized (8-bit) | Quantized (4-bit) |
|------------|-----------------|-------------------|-------------------|
| 7B         | 13 GB           | 7.8 GB            | 3.9 GB            |
| 13B        | 24 GB           | 14.9 GB           | 7.8 GB            |
| 33B        | 60 GB           | 32.4 GB           | 17.2 GB           |

This significant size reduction enables running these models on consumer hardware with limited memory.

```mermaid
flowchart TD
    A["Merged PyTorch Model"] -->|"convert.py"| B["GGML Format"]
    B -->|"quantize"| C["Quantized GGML Model"]
    
    C --> D["CPU Inference"]
    C --> E["GPU Inference"]
    
    C -->|"4-bit quantization"| F["Q4_0/Q4_1 Format"]
    C -->|"8-bit quantization"| G["Q8_0 Format"]
    
    F --- H["7B: ~3.9GB"]
    F --- I["13B: ~7.8GB"]
    F --- J["33B: ~17.2GB"]
    G --- K["7B: ~7.8GB"]
    G --- L["13B: ~14.9GB"]
    G --- M["33B: ~32.4GB"]
```

Sources: [README.md:176-182](), [README_EN.md:186-190]()

## Running Inference

After converting and quantizing your model, you can run inference using the `main` executable provided by llama.cpp.

### Model-Specific Usage

Different models require different command-line parameters:

- For Chinese LLaMA models, use the `-p` parameter to specify the input text:
  ```bash
  ./main -m chinese_llama_model.bin -p "这是一个测试" -n 256
  ```

- For Chinese Alpaca models, use the `-ins` parameter to enable instruction mode:
  ```bash
  ./main -m chinese_alpaca_model.bin -ins -n 256
  ```

### Important Command-Line Parameters

| Parameter | Description |
|-----------|-------------|
| `-m`      | Path to the model file |
| `-p`      | Prompt (for LLaMA models) |
| `-ins`    | Enable instruction mode (for Alpaca models) |
| `-n`      | Number of tokens to generate |
| `-t`      | Number of threads to use |
| `-c`      | Context size (in tokens) |
| `--gpu-layers` | Number of layers to offload to GPU |

Sources: [README.md:101-104](), [README_EN.md:104-108]()

## Advanced Features

### Extended Context Length

llama.cpp supports 8K context length without requiring model modification. This allows processing longer texts and conversations:

```bash
./main -m chinese_alpaca_model.bin -ins -c 8192 -n 256
```

### GPU Acceleration

To utilize your GPU for faster inference, use the `--gpu-layers` parameter:

```bash
./main -m chinese_alpaca_model.bin -ins --gpu-layers 32 -n 256
```

The number of layers you can offload depends on your GPU's VRAM.

Sources: [README.md:59-60](), [README_EN.md:57-58]()

## Troubleshooting

### Common Issues

- **Out of memory errors**: Use more aggressive quantization (4-bit), reduce context size, or decrease batch size
- **Slow inference**: Increase thread count, enable GPU acceleration, or try a smaller model
- **Poor generation quality**: Use less aggressive quantization (8-bit instead of 4-bit)

### Known Issues

- The Chinese-LLaMA 13B model may have compatibility issues with llama.cpp, reporting inconsistent dimensions
- Windows users might experience issues with Unicode text input and output; make sure to use a Unicode-compatible terminal

Sources: [README.md:255-256](), [README_EN.md:266-267]()

## Performance Considerations

When using llama.cpp, consider these factors that affect performance:

- **Quantization level**: 4-bit is faster but may reduce quality; 8-bit is higher quality but slower
- **Thread count**: Higher thread counts improve performance on multi-core CPUs
- **GPU offloading**: Offloading layers to GPU dramatically improves performance if a compatible GPU is available
- **Batch size**: Larger batch sizes process prompts more efficiently but require more memory
- **Context length**: Larger contexts enable longer responses but increase memory usage and processing time

Sources: [README.md:192-193](), [README_EN.md:200-202]()

## Conclusion

llama.cpp provides an efficient way to run Chinese-LLaMA and Chinese-Alpaca models on consumer hardware through quantization and optimized inference. This democratizes access to large language models, allowing users to run them locally without requiring expensive GPU setups.

For users who want private, offline inference capabilities or have limited computational resources, llama.cpp is an excellent choice for deploying these models.

Sources: [README.md:192-197](), [README_EN.md:200-207]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [SHA256.md](SHA256.md)
- [notebooks/gradio_web_demo.ipynb](notebooks/gradio_web_demo.ipynb)
- [pics/banner.png](pics/banner.png)
- [pics/models.png](pics/models.png)
- [pics/screencast.gif](pics/screencast.gif)
- [scripts/inference/patches.py](scripts/inference/patches.py)
- [scripts/openai_server_demo/patches.py](scripts/openai_server_demo/patches.py)

</details>



This page covers advanced technical details, optimizations, and performance tuning techniques for the Chinese-LLaMA-Alpaca models. These topics are primarily intended for users who have already deployed the models and need to optimize performance or overcome memory limitations. For basic installation and usage instructions, see [Installation and Setup](#1.2) and [Model Usage](#2).

## Model Patching

The Chinese-LLaMA-Alpaca models support several patching mechanisms that enhance their capabilities beyond what's available in the original LLaMA architecture. These patches modify the attention mechanisms and position embeddings to improve performance and extend functionality.

### Memory-Efficient Attention Mechanism

A memory-efficient attention implementation is provided using xformers (if installed). This optimization reduces VRAM usage significantly during inference, particularly for longer context lengths.

```mermaid
flowchart TD
    subgraph "Attention Mechanism Options"
        A["Standard Attention"] --> C
        B["Memory-Efficient Attention\n(xformers)"] --> C
        C["Runtime Selection"]
    end
    
    C --> D["LlamaAttention.forward"]
    D --> E["Model Inference"]
    
    classDef default stroke:#333,stroke-width:1px
```

To enable memory-efficient attention, use the `apply_attention_patch()` function with the `use_memory_efficient_attention` parameter set to `True`.

Sources: [scripts/inference/patches.py:32-121](). [scripts/inference/patches.py:175-185]()

### NTK Scaling for Extended Context Length

Neural Tangent Kernel (NTK) scaling is implemented to extend the context length capability of the models beyond the original 2048 tokens. This patch modifies the position embeddings to handle longer sequences by adjusting the base frequency used in the rotary position embeddings.

```mermaid
flowchart TD
    A["Original LLaMA\nRotary Embeddings"] --> B["NTK-Scaled\nRotary Embeddings"]
    B --> C["Extended Context Length"]
    
    subgraph "NTK Scaling Methods"
        D["Fixed Alpha Scaling"] --> F
        E["Auto Scaling"] --> F
        F["Adaptive Frequency\nComputation"]
    end
    
    B --> F
    F --> G["Enhanced Position\nRepresentation"]
    
    classDef default stroke:#333,stroke-width:1px
```

NTK scaling can be applied with either a fixed alpha value or in "auto" mode where it dynamically adjusts based on the sequence length:

```
Fixed Alpha: base = base * alpha^(dim/(dim-2))
Auto Alpha: alpha = (seq_len/1024 - 1) * 1.1
```

This scaling allows the model to better understand positional information in longer contexts by adjusting the frequency spectrum of the rotary embeddings.

Sources: [scripts/inference/patches.py:123-172](). [scripts/inference/patches.py:188-199]()

### Key-Value Cache Optimization

The model supports an optional optimization that stores key-value pairs before applying rotary position embeddings. This can improve efficiency in certain inference scenarios.

```mermaid
flowchart TD
    subgraph "Standard KV Processing"
        A1["Apply RoPE"] --> B1["Store KV Cache"]
    end
    
    subgraph "Optimized KV Processing"
        A2["Store KV Cache"] --> B2["Apply RoPE"]
    end
    
    C["Configuration Flag:\nSTORE_KV_BEFORE_ROPE"] -- "False" --> A1
    C -- "True" --> A2
    
    B1 --> D["Inference"]
    B2 --> D
    
    classDef default stroke:#333,stroke-width:1px
```

This optimization can be enabled through the `apply_attention_patch()` function with the `store_kv_before_rope` parameter set to `True`.

Sources: [scripts/inference/patches.py:51-74](). [scripts/openai_server_demo/patches.py:51-74]()

## Low Memory Optimizations

Running large language models like Chinese-LLaMA-Alpaca requires substantial computational resources. Several optimizations are available to reduce memory requirements and enable inference on devices with limited resources.

### Model Quantization

Quantization reduces model precision to decrease memory requirements while preserving most of the model's performance. The project supports various quantization methods through different backends.

```mermaid
flowchart TD
    A["Full Precision Model\n(FP16/FP32)"] --> B["Quantization Methods"]
    
    subgraph "Quantization Methods"
        C["4-bit Quantization"]
        D["8-bit Quantization"]
    end
    
    B --> C
    B --> D
    
    subgraph "Deployment Options"
        E["llama.cpp\n(GGML Format)"]
        F["Transformers\n(bitsandbytes)"]
        G["GPTQ"]
    end
    
    C --> E
    C --> F
    C --> G
    D --> E
    D --> F
    
    H["Original Model Size"] -- "Reduction" --> I["Quantized Size"]
    
    classDef default stroke:#333,stroke-width:1px
```

Model size comparison after quantization:

| Model Version | FP16 Size | 8-bit Size | 4-bit Size |
|---------------|-----------|------------|------------|
| 7B            | 13 GB     | 7.8 GB     | 3.9 GB     |
| 13B           | 24 GB     | 14.9 GB    | 7.8 GB     |
| 33B           | 60 GB     | 32.4 GB    | 17.2 GB    |

Sources: [README.md:176-182]()

### CPU Inference Optimization

For deploying models on systems without GPUs, several CPU-optimized inference options are available:

1. **llama.cpp**: Provides highly optimized C++ implementation with quantization support
2. **Transformers CPU mode**: Supports inference on CPU with optional quantization
3. **Load-in-8bit mode**: Reduces memory requirements while maintaining reasonable performance

```mermaid
flowchart TD
    A["Chinese-LLaMA-Alpaca Model"] --> B["CPU Deployment Options"]
    
    subgraph "CPU Deployment Options"
        C["llama.cpp\n(Quantized Model)"]
        D["Transformers\n(--cpu flag)"]
        E["8-bit Loading\n(--load_in_8bit)"]
    end
    
    B --> C
    B --> D
    B --> E
    
    C --> F["Local Inference"]
    D --> F
    E --> F
    
    classDef default stroke:#333,stroke-width:1px
```

To run models on CPU with minimal memory requirements, you can combine quantization with CPU-specific optimizations like thread count control and batch size reduction.

Sources: [README.md:192-199](). [notebooks/gradio_web_demo.ipynb:110-133]()

### Web UI with Limited Resources

The project provides a web UI implementation that works well even on systems with limited resources. The gradio demo can be configured to run in CPU-only mode or with 8-bit quantization:

```
python scripts/inference/gradio_demo.py --base_model <path_to_base_model> --lora_model <path_to_lora_model> --load_in_8bit
```

For CPU-only inference:

```
python scripts/inference/gradio_demo.py --base_model <path_to_base_model> --lora_model <path_to_lora_model> --only_cpu
```

Sources: [notebooks/gradio_web_demo.ipynb:110-133]()

## Extended Context Length Handling

The models can be configured to handle longer contexts beyond the original 2048 token limit through various techniques.

### Context Extension Methods

```mermaid
flowchart TD
    A["Original Context\n(2048 tokens)"] --> B["Extended Context Methods"]
    
    subgraph "Context Extension Methods"
        C["NTK Scaling\n(Position Embeddings)"]
        D["KV Cache Optimization"]
        E["llama.cpp 8K Support"]
        F["Transformers 4K+ Support"]
    end
    
    B --> C
    B --> D
    B --> E
    B --> F
    
    G["Longer Context\n(4K-8K tokens)"] --- C
    G --- D
    G --- E
    G --- F
    
    classDef default stroke:#333,stroke-width:1px
```

Key factors when configuring for extended context:

1. **NTK Scaling Alpha**: Controls RoPE frequency scaling (higher values support longer contexts)
2. **Memory Requirements**: Extended contexts increase memory usage proportionally
3. **Inference Speed**: Longer contexts decrease generation speed due to more extensive attention calculations

The default configuration (`patches.py`) provides:
- Optional NTK scaling with configurable alpha
- Memory-efficient attention support through xformers
- Configurable key-value caching approach

Sources: [scripts/inference/patches.py:123-172](). [scripts/openai_server_demo/patches.py:123-172](). [README.md:59-60]()

## Performance Tuning and Best Practices

Optimizing performance of Chinese-LLaMA-Alpaca models involves balancing hardware capabilities, speed requirements, and generation quality.

### Model Selection Guidelines

```mermaid
flowchart TD
    A["Hardware Constraints"] --> B["Model Selection Decision"]
    C["Task Requirements"] --> B
    
    B --> D["Model Size Selection"]
    D --> E["7B Models\n(13GB FP16)"]
    D --> F["13B Models\n(24GB FP16)"]
    D --> G["33B Models\n(60GB FP16)"]
    
    B --> H["Model Type Selection"]
    H --> I["LLaMA Base\n(Text Continuation)"]
    H --> J["Alpaca\n(Instruction Following)"]
    H --> K["Alpaca-Pro\n(Improved Responses)"]
    
    B --> L["Precision Selection"]
    L --> M["Full Precision\n(Best Quality)"]
    L --> N["8-bit\n(Good Balance)"]
    L --> O["4-bit\n(Minimal Resources)"]
    
    classDef default stroke:#333,stroke-width:1px
```

Model selection recommendations:

| Hardware | Recommended Model | Quantization | Notes |
|----------|------------------|--------------|-------|
| High-end GPU (24GB+ VRAM) | 13B or 33B | FP16 or 8-bit | Best quality |
| Mid-range GPU (8-16GB VRAM) | 7B or 13B | 8-bit | Good balance |
| Low-end GPU (<8GB VRAM) | 7B | 4-bit | May sacrifice quality |
| CPU only | 7B | 4-bit | Slower inference |

Sources: [README.md:116-125](). [README.md:90-108]()

### Task-Specific Optimization

Different tasks benefit from different model configurations:

1. **Text generation/continuation**: Use LLaMA models
   - Better for creative writing and free-form generation
   - Less constrained by instruction patterns

2. **Instruction following/Q&A**: Use Alpaca models
   - Enhanced ability to follow instructions and generate coherent responses
   - Pro versions provide longer, more detailed responses
   - Plus versions have improved Chinese language capabilities

3. **General dialogue**: Use Alpaca-Pro models
   - Optimized for natural conversation and detailed responses
   - More consistent quality in multi-turn dialogues

Sources: [README.md:92-108]()

## Troubleshooting Common Issues

### Model Understanding Issues

If the model doesn't seem to understand Chinese or produces low-quality responses:

1. Verify you're using the right model type for your task (LLaMA vs. Alpaca)
2. Check if you're using the correct prompt template for Alpaca models
3. Ensure you've properly merged the LoRA weights with the base model

For Windows users experiencing issues with Chinese understanding or slow generation:

- Check if you're using the correct encoding on Windows
- Verify that Chinese tokens are being properly processed

Sources: [README.md:244-271]()

### Memory-Related Issues

If experiencing out-of-memory errors:

1. Try quantizing the model to 8-bit or 4-bit
2. Reduce batch size or context length
3. Use memory-efficient attention if available
4. Consider using a smaller model (7B instead of 13B or 33B)

For dimension mismatch errors when loading Chinese-LLaMA 13B with llama.cpp:
- This is a known issue mentioned in the FAQ

Sources: [README.md:244-271]()

## Advanced Integration

### Xformers Integration

The `patches.py` modules provide integration with Xformers for memory-efficient attention. This requires installing the Xformers library:

```
pip install xformers
```

Then enable it by applying the attention patch:

```python
from patches import apply_attention_patch
apply_attention_patch(use_memory_efficient_attention=True)
```

Sources: [scripts/inference/patches.py:7-14](). [scripts/inference/patches.py:175-185]()

### API Server Optimization

The OpenAI-compatible API server supports the same advanced optimizations through its own version of the patches module. Key parameters for the server include:

1. `--model`: Path to the model
2. `--lora_model`: Path to LoRA weights (if using separately)
3. `--use_memory_efficient_attention`: Enable xformers optimization
4. `--alpha`: NTK scaling parameter for extended context

Running the optimized API server for long-context applications:

```
python scripts/openai_server_demo/openai_api_server.py --model /path/to/model --alpha 2.0 --use_memory_efficient_attention
```

Sources: [scripts/openai_server_demo/patches.py:175-199]()

This comprehensive optimization approach allows Chinese-LLaMA-Alpaca models to be deployed across a wide range of hardware configurations while maintaining the best possible performance for each scenario.

---

# Page: Model Patching

# Model Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [SHA256.md](SHA256.md)
- [notebooks/gradio_web_demo.ipynb](notebooks/gradio_web_demo.ipynb)
- [pics/banner.png](pics/banner.png)
- [pics/models.png](pics/models.png)
- [pics/screencast.gif](pics/screencast.gif)
- [scripts/inference/patches.py](scripts/inference/patches.py)
- [scripts/openai_server_demo/patches.py](scripts/openai_server_demo/patches.py)

</details>



This page documents the model patching mechanisms used in the Chinese-LLaMA-Alpaca project. Model patching refers to runtime modifications applied to the model architecture to enhance performance, optimize memory usage, or extend capabilities without requiring retraining. For information about model merging and conversion, see [Model Merging](#2.2).

## Overview

Model patching in Chinese-LLaMA-Alpaca provides several important enhancements:

1. **Memory-efficient attention** - Using xformers library to reduce VRAM requirements
2. **Rotary Position Embedding (RoPE) optimizations** - Alternative implementations for handling positional information
3. **NTK (Neural Tangent Kernel) scaling** - Technique for extending context length beyond training length

These patches can be applied at runtime to improve the model's performance characteristics without changing its knowledge or capabilities.

```mermaid
flowchart TD
    subgraph "Original LLaMA Architecture"
        orig_attn["Standard\nLLaMA Attention"]
        orig_rope["Standard\nRoPE Implementation"]
        orig_ctx["Limited\nContext Length"]
    end
    
    subgraph "Patching System"
        mem_patch["Memory-Efficient\nAttention Patch"]
        rope_patch["RoPE\nApplication Patch"]
        ntk_patch["NTK\nScaling Patch"]
    end
    
    subgraph "Patched LLaMA Architecture"
        patched_attn["Optimized\nLLaMA Attention"]
        patched_rope["Modified\nRoPE Implementation"]
        patched_ctx["Extended\nContext Length"]
    end
    
    orig_attn --> mem_patch --> patched_attn
    orig_rope --> rope_patch --> patched_rope
    orig_ctx --> ntk_patch --> patched_ctx
```

Sources: [scripts/inference/patches.py](), [scripts/openai_server_demo/patches.py]()

## Memory-Efficient Attention

LLaMA uses self-attention mechanisms that can be memory-intensive, especially for longer sequences. The memory-efficient attention patch replaces the standard attention implementation with an optimized version that can use the xformers library when available.

### Implementation

The memory-efficient attention patch replaces the `forward` method of the `LlamaAttention` class. The patched version can:

1. Use xformers' memory-efficient attention implementation when available
2. Fall back to standard attention computation when xformers is not available
3. Optimize the storage of key and value states for better memory utilization

```mermaid
flowchart LR
    subgraph "Standard Attention"
        q1["Query"]
        k1["Key"]
        v1["Value"]
        attn1["Q·K^T Multiplication"]
        soft1["Softmax"]
        out1["Output"]
        q1 --> attn1
        k1 --> attn1
        attn1 --> soft1
        soft1 --> out1
        v1 --> out1
    end
    
    subgraph "Memory-Efficient xformers Attention"
        q2["Query"]
        k2["Key"]
        v2["Value"]
        mem_attn["memory_efficient_attention()"]
        out2["Output"]
        q2 --> mem_attn
        k2 --> mem_attn
        v2 --> mem_attn
        mem_attn --> out2
    end
```

The memory-efficient attention is implemented in the `xformers_forward` function, which can be applied to the LLaMA model using the `apply_attention_patch` function.

Sources: [scripts/inference/patches.py:32-121](), [scripts/openai_server_demo/patches.py:32-121]()

## Rotary Position Embedding Optimizations

Rotary Position Embeddings (RoPE) are used in LLaMA to incorporate positional information into the attention mechanism. The patching system provides an alternative implementation for applying RoPE to key and query tensors.

### Standard vs. Patched RoPE Application

The standard approach applies RoPE to query and key tensors before concatenating with past key-value pairs. The patched approach offers an alternative where key-value pairs can be stored before applying RoPE, which can be beneficial in certain inference scenarios.

```mermaid
flowchart TD
    subgraph "Standard RoPE Flow"
        s1["Project Hidden States\nto Q/K/V"]
        s2["Apply RoPE to Q/K"]
        s3["Concatenate with Past KV"]
        s4["Store for Next Step"]
        s1 --> s2 --> s3 --> s4
    end
    
    subgraph "Patched RoPE Flow (STORE_KV_BEFORE_ROPE=True)"
        p1["Project Hidden States\nto Q/K/V"]
        p2["Concatenate with Past KV"]
        p3["Store for Next Step"]
        p4["Apply RoPE to Q/K"]
        p1 --> p2 --> p3 --> p4
    end
```

The alternative RoPE application is implemented through the `apply_rotary_pos_emb_single` function and controlled by the `STORE_KV_BEFORE_ROPE` flag in the patching system.

Sources: [scripts/inference/patches.py:22-29](), [scripts/inference/patches.py:51-74](), [scripts/openai_server_demo/patches.py:22-29](), [scripts/openai_server_demo/patches.py:51-74]()

## NTK Scaling for Extended Context

One of the most significant patches is the NTK (Neural Tangent Kernel) scaling technique, which allows the model to handle sequences longer than it was trained on by adjusting the positional embeddings.

### How NTK Scaling Works

NTK scaling modifies the base frequency used in RoPE calculations, effectively "stretching" the positional embeddings to accommodate longer contexts:

```mermaid
flowchart LR
    subgraph "Standard RoPE (Limited Context)"
        orig_pos["Position IDs"]
        orig_freq["Standard\nFrequency Base"]
        orig_calc["sin/cos\nCalculation"]
        orig_out["Limited Context\nRoPE Embeddings"]
        orig_pos --> orig_calc
        orig_freq --> orig_calc
        orig_calc --> orig_out
    end
    
    subgraph "NTK-Scaled RoPE (Extended Context)"
        ntk_pos["Position IDs"]
        ntk_alpha["Alpha Scaling\nParameter"]
        ntk_freq["Scaled\nFrequency Base"]
        ntk_calc["sin/cos\nCalculation"]
        ntk_out["Extended Context\nRoPE Embeddings"]
        ntk_pos --> ntk_calc
        ntk_alpha --> ntk_freq
        ntk_freq --> ntk_calc
        ntk_calc --> ntk_out
    end
```

The NTK scaling can be configured with:
- A fixed alpha value (e.g., 2.0) which uniformly scales the positional embeddings
- An "auto" mode that dynamically adjusts the scaling based on the sequence length

Sources: [scripts/inference/patches.py:124-172](), [scripts/openai_server_demo/patches.py:124-172]()

## Applying Patches

The model patching system provides functions to apply these patches to a loaded model:

```mermaid
flowchart TD
    load["Load Model"]
    check_xf["Check for\nxformers Availability"]
    apply_attn["apply_attention_patch()\nReplaces Attention Implementation"]
    apply_ntk["apply_ntk_scaling_patch()\nReplaces RoPE Implementation"]
    inference["Run Model Inference"]
    
    load --> check_xf
    check_xf -->|Available| apply_attn
    check_xf -->|Not Available| apply_ntk
    apply_attn --> apply_ntk
    apply_ntk --> inference
```

### Patch Application Functions

1. **`apply_attention_patch(use_memory_efficient_attention=False, store_kv_before_rope=False)`**
   - Enables memory-efficient attention when xformers is available
   - Controls whether to store KV states before applying RoPE

2. **`apply_ntk_scaling_patch(alpha)`**
   - Applies NTK scaling with the specified alpha parameter
   - Can be a float value or "auto" for dynamic scaling

Sources: [scripts/inference/patches.py:175-199](), [scripts/openai_server_demo/patches.py:175-199]()

## Usage Examples

The patches are typically applied right after loading the model and before running inference:

| Context | Patching Code |
|---------|---------------|
| Inference Scripts | `apply_attention_patch(use_memory_efficient_attention=True)` <br> `apply_ntk_scaling_patch(alpha=2.0)` |
| OpenAI API Server | `apply_attention_patch(use_memory_efficient_attention=True)` <br> `apply_ntk_scaling_patch(alpha="auto")` |
| Low-Memory Devices | `apply_attention_patch(use_memory_efficient_attention=False)` <br> `apply_ntk_scaling_patch(alpha=1.0)` |

Sources: [scripts/inference/patches.py](), [scripts/openai_server_demo/patches.py]()

## Benefits and Considerations

### Benefits

- **Reduced memory usage**: Memory-efficient attention can significantly reduce VRAM requirements
- **Extended context window**: NTK scaling allows processing longer texts than the model was trained on
- **Optimized inference**: Alternative RoPE implementation can improve inference speed in some cases

### Considerations

- **Xformers dependency**: Memory-efficient attention requires the xformers library
- **Potential quality impact**: Extreme NTK scaling may affect model quality, especially for very long contexts
- **Compatibility**: Not all frameworks support these patches (primarily for Hugging Face Transformers)

Sources: [scripts/inference/patches.py](), [scripts/openai_server_demo/patches.py]()

---

# Page: Low Memory Optimizations

# Low Memory Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [SHA256.md](SHA256.md)
- [notebooks/gradio_web_demo.ipynb](notebooks/gradio_web_demo.ipynb)
- [pics/banner.png](pics/banner.png)
- [pics/models.png](pics/models.png)
- [pics/screencast.gif](pics/screencast.gif)
- [scripts/langchain/langchain_qa.py](scripts/langchain/langchain_qa.py)
- [scripts/merge_llama_with_chinese_lora_low_mem.py](scripts/merge_llama_with_chinese_lora_low_mem.py)

</details>



This page documents methods for working with Chinese-LLaMA-Alpaca models in memory-constrained environments. It provides techniques and tools to merge, convert, and run models on consumer hardware with limited RAM and GPU memory. For information about general model usage, see [Model Usage](#2).

## Memory Requirements

Before discussing optimizations, let's understand baseline memory requirements for different model sizes:

| Model Size | FP16 Original | 8-bit Quantized | 4-bit Quantized |
|:----------:|:-------------:|:---------------:|:---------------:|
| 7B         | 13 GB         | 7.8 GB          | 3.9 GB          |
| 13B        | 24 GB         | 14.9 GB         | 7.8 GB          |
| 33B        | 60 GB         | 32.4 GB         | 17.2 GB         |
| 65B        | 120 GB        | ~60 GB          | 38.5 GB         |

Sources: [README.md:176-182]()

## Low-Memory Model Merging

Merging base LLaMA models with Chinese LoRA weights typically requires substantial RAM. For memory-constrained environments, the project provides a specialized script.

### Memory-Efficient Merging Process

```mermaid
flowchart TD
    Start([Start]) --> LoadArgs["Parse arguments\n(base model, LoRA, output path)"]
    LoadArgs --> Verify["Verify tokenizer compatibility"]
    Verify --> LoadBase["Load base model shard by shard"]
    LoadBase --> ProcessOne["Process one model shard"]
    ProcessOne --> MergeWeights["Merge base weights with LoRA"]
    MergeWeights --> SaveShard["Save processed shard"]
    SaveShard --> GC["Force garbage collection"]
    GC --> NextShard{"More\nshards?"}
    NextShard -->|Yes| ProcessOne
    NextShard -->|No| MergeAll["Merge all processed shards"]
    MergeAll --> SaveTokenizer["Save tokenizer and configs"]
    SaveTokenizer --> End([End])
```

### Key Memory Optimization Techniques

The script employs several techniques to minimize memory usage:

1. **Shard-by-shard processing**: Processes model files one at a time instead of loading the entire model
2. **Immediate garbage collection**: Forces memory cleanup after each operation
3. **Incremental weight merging**: Applies LoRA weights to one tensor at a time
4. **Temporary file storage**: Saves intermediate results to disk rather than keeping them in memory

### Using the Low-Memory Merging Script

```bash
python merge_llama_with_chinese_lora_low_mem.py \
    --base_model path/to/llama/model \
    --lora_model path/to/chinese/lora \
    --output_type [pth|huggingface] \
    --output_dir path/to/output/dir
```

You can merge multiple LoRA weights sequentially by providing a comma-separated list to `--lora_model`.

Sources: [scripts/merge_llama_with_chinese_lora_low_mem.py:1-345]()

## Quantization Approaches

Quantization reduces model precision to decrease memory requirements while maintaining most of the model's capabilities.

### Quantization Workflow

```mermaid
flowchart LR
    Original["Original Model\n(FP16)"] --> Q8["8-bit Quantization\n(~50% size reduction)"]
    Original --> Q4["4-bit Quantization\n(~75% size reduction)"]
    
    subgraph "Quantization Methods"
        LLCPP["llama.cpp\nQuantization"]
        HF8bit["Transformers\n8-bit Loading"]
        GPTQ["GPTQ\nQuantization"]
    end
    
    Q8 --- LLCPP
    Q8 --- HF8bit
    Q4 --- LLCPP
    Q4 --- GPTQ
    
    LLCPP --> Deploy["Deployment"]
    HF8bit --> Deploy
    GPTQ --> Deploy
```

### Memory-Precision Tradeoffs

* **8-bit quantization**: Good balance of performance and memory usage; approximately 50% size reduction
* **4-bit quantization**: Maximum memory savings; approximately 75% size reduction with some quality degradation
* **GGML format**: Specialized format for llama.cpp that enables efficient CPU inference

Sources: [README.md:182-182](), [README.md:192-199]()

## Deployment Options for Limited Hardware

The project supports multiple deployment methods optimized for memory-constrained environments.

### Memory-Efficient Inference Options

| Method | Platform | CPU Support | GPU Support | Quantization | GUI | Memory Efficiency |
|:-------|:--------:|:-----------:|:-----------:|:------------:|:---:|:----------------:|
| llama.cpp | General | ✅ | ✅ | ✅ | ❌ | Excellent |
| Transformers | General | ✅ | ✅ | ✅ | ✅ | Good |
| text-generation-webui | General | ✅ | ✅ | ✅ | ✅ | Good |
| LlamaChat | MacOS | ✅ | ❌ | ✅ | ✅ | Good |
| Gradio Demo | General | ✅ | ✅ | ✅ | ✅ | Moderate |

Sources: [README.md:192-199]()

### Optimized Inference Setup by Hardware Type

```mermaid
flowchart TD
    Start([Start]) --> CheckHW["Check Available Hardware"]
    CheckHW --> HasGPU{"Has GPU with\nsufficient VRAM?"}
    HasGPU -->|Yes, >24GB| FullPrec["Full Precision\nTransformers or WebUI"]
    HasGPU -->|Yes, 8-24GB| GPU8bit["8-bit Quantized\nTransformers or WebUI"]
    HasGPU -->|No/Limited| CPUOptions["CPU Options"]
    
    CPUOptions --> LLCPP["llama.cpp with 4-bit\nQuantization"]
    CPUOptions --> TransCPU["Transformers with\n--only_cpu flag"]
    CPUOptions --> WebUICPU["text-generation-webui\nwith --cpu flag"]
    
    FullPrec --> ModelSize{"Select\nModel Size"}
    GPU8bit --> ModelSize
    LLCPP --> ModelSize
    TransCPU --> ModelSize
    WebUICPU --> ModelSize
    
    ModelSize -->|"7B"| Small["Good for\n8GB+ RAM"]
    ModelSize -->|"13B"| Medium["Better for\n16GB+ RAM"]
    ModelSize -->|"33B"| Large["Best for\n32GB+ RAM"]
```

Sources: [README.md:192-199](), [notebooks/gradio_web_demo.ipynb:110-132]()

## Practical Examples

### Example 1: Running on a Laptop with 16GB RAM

For laptops with limited RAM (16GB) and no dedicated GPU or with small VRAM:

1. Choose the 7B model variant
2. Use llama.cpp with 4-bit quantization
   - Memory usage: ~3.9GB
   - Reasonable inference speed on CPU
3. Alternative: Use Transformers with 8-bit quantization and CPU mode

```bash
# Example command for llama.cpp with 4-bit quantization
./main -m chinese-alpaca-7b-q4.gguf -ins -t 8 -c 2048

# Example command for Transformers with CPU
python inference_hf.py --model_path chinese-alpaca-7b --only_cpu --with_prompt
```

### Example 2: Low-Memory Model Merging

To merge LLaMA with Chinese LoRA weights on a machine with 16GB RAM:

1. Use the low-memory merging script
2. Process one model file at a time
3. Break down the merging process with intermediate saves

```bash
# Example command for low-memory merging
python merge_llama_with_chinese_lora_low_mem.py \
    --base_model llama-7b \
    --lora_model chinese-llama-lora-7b \
    --output_type huggingface \
    --output_dir chinese-llama-7b-merged
```

### Example 3: Running on Google Colab with Limited GPU

For Google Colab with T4 GPU (16GB VRAM):

1. Use the Gradio demo notebook with 8-bit quantization
2. Load smaller model variants (7B recommended)

```bash
# In the notebook, use this command
python gradio_demo.py --base_model path_to_base --lora_model path_to_lora --load_in_8bit
```

Sources: [notebooks/gradio_web_demo.ipynb:110-132](), [scripts/merge_llama_with_chinese_lora_low_mem.py:3-8]()

## Optimizing LangChain Integration

When using Chinese-LLaMA-Alpaca models with LangChain for document Q&A or other applications, additional memory optimizations apply:

```mermaid
flowchart LR
    subgraph "Memory Optimization for LangChain"
        ChunkSize["Reduce chunk_size\n(texts in langchain_qa.py)"]
        Load8bit["Enable 8-bit loading"]
        UseSmaller["Use smaller\nmodel variant"]
        CacheManagement["Manage embedding\ncache size"]
    end
    
    ChunkSize --> BetterMemory["Reduced\nMemory Usage"]
    Load8bit --> BetterMemory
    UseSmaller --> BetterMemory
    CacheManagement --> BetterMemory
    
    BetterMemory --> EnablesQA["Enables Document QA\non consumer hardware"]
```

The LangChain script allows controlling chunk size, which affects memory usage during document processing. Reducing `chunk_size` values in `langchain_qa.py` can help when memory is limited.

Sources: [scripts/langchain/langchain_qa.py:65-66]()

## Advanced Memory Optimization

### Streaming Generation

Enabling token streaming reduces peak memory usage during inference by processing generated tokens one at a time rather than allocating memory for the entire response at once.

### Attention Implementation

The attention implementation in transformers can be optimized for memory by setting:
- `--use_flash_attention_2` when available on supported GPUs
- Using `--attn_implementation=eager` as a fallback

### Multi-GPU Deployment

For 33B and larger models, memory requirements often exceed a single GPU. Distribute the model across multiple GPUs:

```bash
# Example for multi-GPU deployment
CUDA_VISIBLE_DEVICES=0,1 python inference_hf.py --model_path chinese-alpaca-33b
```

The transformers library will automatically distribute model layers across available GPUs.

Sources: [README.md:176-182](), [notebooks/gradio_web_demo.ipynb:110-132]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_EN.yml](.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_EN.yml)
- [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_ZH.yml](.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_ZH.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [SHA256.md](SHA256.md)
- [notebooks/gradio_web_demo.ipynb](notebooks/gradio_web_demo.ipynb)
- [pics/banner.png](pics/banner.png)
- [pics/models.png](pics/models.png)
- [pics/screencast.gif](pics/screencast.gif)

</details>



This page provides essential information for developers and contributors who want to work with the Chinese-LLaMA-Alpaca project, including guidelines for issue reporting, understanding the codebase structure, and contributing to development. For specific guidance on model usage, please see [Model Usage](#2), and for training details, refer to [Training System](#3).

## Development Overview

The Chinese-LLaMA-Alpaca project consists of a set of tools and models for creating and using Chinese-adapted versions of LLaMA and Alpaca language models. For developers, the project offers multiple entry points depending on your interests:

1. **Model development**: Working with LoRA adapters, vocabulary expansion, and model merging
2. **Training pipeline**: Contributing to pre-training and instruction fine-tuning scripts
3. **Inference development**: Improving model deployment, API services, and integration options
4. **Evaluation system**: Enhancing benchmarking capabilities for model performance

```mermaid
flowchart TD
    subgraph "Developer Entry Points"
        ModelDev["Model Development"]
        TrainingDev["Training Pipeline"]
        InferenceDev["Inference Development"]
        EvalDev["Evaluation System"]
    end

    subgraph "Code Organization"
        ModelCode["Model Definition Code<br>- LoRA modules<br>- Tokenizer extensions"]
        TrainingCode["Training Scripts<br>- Pre-training<br>- Instruction tuning"]
        InferenceCode["Inference Code<br>- HF Inference<br>- Web UI<br>- API Server"]
        EvalCode["Evaluation Code<br>- C-Eval scripts"]
    end

    ModelDev --> ModelCode
    TrainingDev --> TrainingCode
    InferenceDev --> InferenceCode
    EvalDev --> EvalCode
```

Sources: [README.md:40-60](), [README_EN.md:39-58]()

## Development Environment

To set up a development environment for working with the Chinese-LLaMA-Alpaca codebase:

1. Clone the repository:
   ```bash
   git clone https://github.com/ymcui/Chinese-LLaMA-Alpaca.git
   cd Chinese-LLaMA-Alpaca
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   pip install peft==0.3.0
   pip install gradio
   pip install sentencepiece
   ```

3. For specific functionality, additional packages may be required:
   ```bash
   # For quantization
   pip install bitsandbytes
   
   # For LangChain integration
   pip install langchain
   ```

4. Verify your setup by running basic inference tests or exploring the scripts directory

Sources: [README.md:65-73](), [notebooks/gradio_web_demo.ipynb:67-79]()

## Project Structure

The Chinese-LLaMA-Alpaca repository follows a structured organization that developers should understand before contributing:

```mermaid
flowchart TD
    Root["Chinese-LLaMA-Alpaca/"] --> Scripts["scripts/"]
    Root --> Examples["examples/"]
    Root --> Notebooks["notebooks/"]
    Root --> Pics["pics/"]
    Root --> Docs["Documentation Files"]
    
    Scripts --> Training["training/<br>Pre-training and SFT scripts"]
    Scripts --> Inference["inference/<br>Model inference scripts"]
    Scripts --> MergeTokenizer["merge_tokenizer/<br>Vocabulary expansion"]
    Scripts --> LangChain["langchain/<br>LangChain integration"]
    
    Training --> PretrainScript["run_clm_pt_with_peft.py<br>Pre-training script"]
    Training --> SFTScript["run_clm_sft_with_peft.py<br>Instruction fine-tuning script"]
    
    Inference --> HFInference["inference_hf.py<br>Transformers inference"]
    Inference --> GradioDemo["gradio_demo.py<br>Web UI demo"]
    Inference --> APIServer["openai_api_server.py<br>OpenAI-compatible API"]
    
    MergeTokenizer --> TokenMerger["merge_tokenizers.py<br>Tokenizer expansion tool"]
    
    Docs --> README["README.md/README_EN.md<br>Project documentation"]
    Docs --> SHA256["SHA256.md<br>Model checksum verification"]
```

Sources: [README.md:235-240](), [README_EN.md:245-251]()

## Development Workflow

The development workflow in the Chinese-LLaMA-Alpaca project typically involves the following stages:

1. **Model adaptation**: Expand vocabulary and adapt base models for Chinese language
2. **Training**: Pre-train models on Chinese data or fine-tune with instruction data
3. **Evaluation**: Test model performance on benchmarks (e.g., C-Eval)
4. **Deployment**: Implement inference methods for practical use

This diagram illustrates the development workflow for creating and deploying Chinese LLaMA and Alpaca models:

```mermaid
flowchart LR
    subgraph "Base Model"
        OrigLLaMA["Original LLaMA Model"]
    end
    
    subgraph "Model Development"
        VocabExp["Vocabulary Expansion<br>merge_tokenizers.py"]
        PreTrain["Pre-training<br>run_clm_pt_with_peft.py"]
        InsTune["Instruction Fine-tuning<br>run_clm_sft_with_peft.py"]
    end
    
    subgraph "Model Release"
        LoRAModel["LoRA Weight Files<br>adapter_model.bin"]
        MergeModel["Model Merging<br>merge_llama_with_chinese_lora.py"]
        FinalModel["Deployable Models<br>HF or PyTorch format"]
    end
    
    subgraph "Deployment"
        Inference["Inference Options<br>- Transformers<br>- Gradio UI<br>- API Server<br>- LangChain<br>- llama.cpp"]
    end
    
    OrigLLaMA --> VocabExp
    VocabExp --> PreTrain
    PreTrain --> InsTune
    InsTune --> LoRAModel
    OrigLLaMA --> MergeModel
    LoRAModel --> MergeModel
    MergeModel --> FinalModel
    FinalModel --> Inference
```

Sources: [README.md:20-31](), [README_EN.md:20-31]()

## Scripts Directory Structure

The `scripts` directory contains code organized by function:

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `training/` | Model training scripts | `run_clm_pt_with_peft.py` (pre-training)<br>`run_clm_sft_with_peft.py` (instruction tuning) |
| `inference/` | Inference and deployment | `inference_hf.py` (Transformers)<br>`gradio_demo.py` (web UI)<br>`openai_api_server.py` (API server) |
| `merge_tokenizer/` | Tokenizer adaptation | `merge_tokenizers.py` (tokenizer expansion) |
| `langchain/` | LangChain integration | Various integration examples |

Developers should consult the appropriate directories based on which component they want to work with.

Sources: [README.md:239-240](), [README_EN.md:249-251]()

## Issue Reporting

When reporting issues with the Chinese-LLaMA-Alpaca project, please follow these guidelines to ensure efficient resolution:

1. **Before submitting**:
   - Check the [FAQ section](https://github.com/ymcui/Chinese-LLaMA-Alpaca/wiki/FAQ) to see if your issue is already addressed
   - Search existing issues to avoid duplicates
   - Verify model integrity using SHA256 checksums provided in SHA256.md

2. **Use the provided templates**:
   - The project has templates for both English and Chinese issue reports
   - Fill out all required fields in the template

3. **Include essential information**:
   - Issue type (download, conversion, training, inference, etc.)
   - Base model type (LLaMA-7B, Alpaca-13B, etc.)
   - Operating system
   - Detailed description of the problem
   - Complete command used (for code-related issues)
   - Dependency versions
   - Error logs or screenshots

```mermaid
flowchart TD
    Start["Issue Encountered"] --> CheckFAQ["Check FAQ and<br>Existing Issues"]
    CheckFAQ --> NotSolved["Not Solved"]
    NotSolved --> Verify["Verify Model Integrity<br>Check SHA256.md"]
    Verify --> UseTemplate["Use Issue Template<br>English or Chinese"]
    UseTemplate --> IncludeInfo["Include:<br>1. Issue Type<br>2. Model Type<br>3. OS<br>4. Description<br>5. Commands<br>6. Dependencies<br>7. Logs"]
    IncludeInfo --> Submit["Submit Issue"]
```

Sources: [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_EN.yml:5-88](), [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_ZH.yml:5-88](), [README.md:309-316]()

## Model Verification

Developers working with model files should always verify file integrity using the SHA256 checksums provided in the repository. This is a critical step in the development workflow:

1. Download model files from the provided sources
2. Verify checksums against the published values in SHA256.md
3. Report discrepancies if checksums don't match

This verification process helps prevent issues caused by corrupted or incomplete downloads.

For verification, use the following commands based on your operating system:

- **macOS**: `shasum -a 256 your-model-file`
- **Linux**: `sha256sum your-model-file`
- **Windows**: `certutil -hashfile your-model-file sha256`

Sources: [SHA256.md:3-4](), [SHA256.md:103-121]()

## Contributing Guidelines

When contributing to the Chinese-LLaMA-Alpaca project, please follow these guidelines:

1. **Code contributions**:
   - Ensure code is well-documented
   - Follow the project's existing code style
   - Test your changes thoroughly
   - Include relevant updates to documentation

2. **Documentation contributions**:
   - Keep language clear and concise
   - Update relevant sections in both English and Chinese
   - Ensure examples are accurate and up-to-date

3. **Issues and discussions**:
   - Use the provided templates for issue reporting
   - Be respectful and constructive in discussions
   - Clearly separate feature requests from bug reports

4. **Model development**:
   - Document any changes to model architecture
   - Provide benchmark results when introducing model improvements
   - Include instructions for reproducing training results

Remember that the project is maintained by volunteers, so be patient when waiting for responses to issues or pull requests.

Sources: [README.md:311-316](), [README_EN.md:307-310]()

---

# Page: Issue Reporting

# Issue Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_EN.yml](.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_EN.yml)
- [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_ZH.yml](.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_ZH.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [README.md](README.md)
- [SHA256.md](SHA256.md)
- [pics/screencast.gif](pics/screencast.gif)

</details>



This document provides guidance on how to effectively report issues for the Chinese-LLaMA-Alpaca project. Following these guidelines will help developers understand and address problems more efficiently.

## Purpose and Scope

This page documents the proper procedures for reporting issues with the Chinese-LLaMA-Alpaca repository. It covers required pre-checks, using issue templates, and best practices for providing complete information. For common problems and their solutions, please refer to the [FAQ](#6) page. For questions about the structure of repository scripts, see the [Scripts Directory Structure](#7.2) page.

## Issue Reporting Workflow

Before creating an issue, follow this workflow to ensure your report contains the necessary information and avoids duplication:

```mermaid
flowchart TD
    Start["User encounters a problem"] --> CheckFAQ["Check FAQ and documentation"]
    CheckFAQ --> FAQSolved{"Problem solved?"}
    FAQSolved -->|"Yes"| End["No need to report"]
    FAQSolved -->|"No"| CheckIssues["Search existing issues"]
    
    CheckIssues --> Found{"Similar issue exists?"}
    Found -->|"Yes"| CommentExisting["Add information to existing issue"]
    Found -->|"No"| VerifySHA["Verify model integrity\n(Check SHA256.md)"]
    
    VerifySHA --> SelectTemplate["Select issue template\nISSUE_TEMPLATE_EN.yml or\nISSUE_TEMPLATE_ZH.yml"]
    SelectTemplate --> FillFields["Complete all required fields"]
    FillFields --> SubmitIssue["Submit issue"]
    
    SubmitIssue --> MaintainerReview["Issue reviewed by maintainers"]
    MaintainerReview --> Valid{"Issue valid?"}
    Valid -->|"No"| ClosedStale["Issue closed or marked stale\nby stable-bot"]
    Valid -->|"Yes"| Resolution["Issue addressed"]
    
    CommentExisting --> End
    ClosedStale --> End
    Resolution --> End
```

Sources: [README.md:310-315](), [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_EN.yml](), [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_ZH.yml](), [SHA256.md]()

## Pre-Reporting Checks

Before submitting an issue, you must verify:

1. **Latest Code**: Ensure you're using the most recent repository code
2. **Wiki Documentation**: Confirm you've followed all documented steps
3. **FAQ Check**: Read the FAQ section for common solutions
4. **Existing Issues**: Search for similar problems already reported
5. **Third-Party Issues**: For problems with external tools (llama.cpp, text-generation-webui, etc.), check their respective repositories
6. **Model Integrity**: Verify model checksums using [SHA256.md](https://github.com/ymcui/Chinese-LLaMA-Alpaca/blob/main/SHA256.md)

Sources: [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_EN.yml:8-23](), [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_ZH.yml:8-23]()

## Issue Templates Structure

The project provides two issue templates with identical structure - one in English and one in Chinese:

```mermaid
classDiagram
    class "GitHub_Issue" {
        +mustchecks: Required validations
        +question-type: Issue category
        +model-type: Base model
        +operating-system: OS platform
        +question-detailed: Problem description
        +dependencies: Software versions
        +logs: Error output
    }
    
    class "mustchecks" {
        +Latest code verification
        +Wiki reference check
        +FAQ search validation
        +Third-party plugin check
        +SHA256 verification
    }
    
    class "question-type" {
        +Download issue
        +Model conversion/merging
        +Training/fine-tuning
        +Model inference
        +Quantization/deployment
        +Performance issue
        +Other issues
    }
    
    class "model-type" {
        +LLaMA models (7B/13B/33B)
        +LLaMA-Plus models
        +Alpaca models
        +Alpaca-Plus models
    }
    
    "GitHub_Issue" --> "mustchecks"
    "GitHub_Issue" --> "question-type"
    "GitHub_Issue" --> "model-type"
```

Sources: [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_EN.yml](), [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_ZH.yml]()

## Template Fields

The issue templates collect the following information:

| Field | ID in YAML | Purpose | Required |
|-------|------------|---------|----------|
| Pre-checks | `mustchecks` | Ensure common solutions are checked | Yes |
| Issue Type | `question-type` | Categorize the problem | Yes |
| Base Model | `model-type` | Specify which model has issues | Yes |
| Operating System | `operating-system` | Provide environment information | Yes |
| Detailed Description | `question-detailed` | Explain the problem with commands | Yes |
| Dependencies | `dependencies` | List software versions | For code issues |
| Logs/Screenshots | `logs` | Provide execution outputs | Recommended |

Sources: [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_EN.yml:24-88](), [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_ZH.yml:24-88]()

## Issue Categories and Required Information

Different issue types require specific information:

### Download Issues
- Download source (Hugging Face, Google Drive, Baidu Pan)
- Error messages 
- Network environment details

### Model Conversion and Merging
- Original model source and version
- LoRA adapters being used
- Complete command with error output
- System resources (RAM, disk space)

### Training and Fine-tuning
- Training script and parameters
- Hardware configuration (GPU type, memory)
- Complete error logs
- Dependencies with specific versions

### Model Inference
- Model type and format
- Inference method (transformers, llama.cpp, etc.)
- Input prompts and unexpected outputs
- Complete command and error logs

### Quantization and Deployment
- Original model format and target format
- Quantization method and bits (4-bit, 8-bit)
- Deployment platform
- Error messages and resource limitations

### Performance Issues
- Detailed description of expected vs. actual performance
- Example prompts with problematic responses
- Hardware configuration
- Comparison with other models (if applicable)

Sources: [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_EN.yml:24-36](), [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_ZH.yml:24-36]()

## Issue Resolution Process

```mermaid
flowchart LR
    Issue["Issue submitted"] --> Triage["Maintainer triage"]
    
    Triage --> CategoryCheck{"Issue category analysis"}
    
    CategoryCheck -->|"Download"| DownloadCheck["Check SHA256\nVerify network access"]
    CategoryCheck -->|"Conversion"| ConversionCheck["Check memory requirements\nVerify model versions"]
    CategoryCheck -->|"Inference"| InferenceCheck["Check dependencies\nValidate input formats"]
    CategoryCheck -->|"Training"| TrainingCheck["Check hardware requirements\nValidate script parameters"]
    
    DownloadCheck --> Resolution["Resolution path"]
    ConversionCheck --> Resolution
    InferenceCheck --> Resolution
    TrainingCheck --> Resolution
    
    Resolution -->|"Code fix needed"| PRFix["Create pull request"]
    Resolution -->|"Documentation issue"| WikiUpdate["Update Wiki"]
    Resolution -->|"User configuration"| Guidance["Provide user guidance"]
    Resolution -->|"Duplicate/invalid"| StableBot["Handled by stable-bot"]
    
    PRFix --> Closed["Issue closed"]
    WikiUpdate --> Closed
    Guidance --> Closed
    StableBot --> Closed
```

Sources: [README.md:310-315]()

## Best Practices for Effective Issue Reporting

1. **Be Specific**: Provide exact commands, error messages, and expected outcomes
2. **Be Complete**: Include all relevant information in the initial report
3. **Be Reproducible**: Ensure your issue can be reproduced following your steps
4. **Use Code Blocks**: Format commands and logs properly with triple backticks
5. **One Issue Per Report**: Keep each issue focused on a single problem
6. **Stay Engaged**: Respond to follow-up questions from maintainers

## Example of a Good Issue Report

```
## Type of Issue
Model inference

## Base Model
Chinese-Alpaca-Plus-13B

## Operating System
Linux (Ubuntu 20.04)

## Detailed Description
When running inference with the following command:
```
python scripts/inference/inference_hf.py --model_path /path/to/merged/model --with_prompt
```
I encounter the following error: [detailed error message]

## Dependencies
```
transformers==4.30.2
peft==0.4.0
torch==2.0.1
```

## Execution logs
```
[Complete log output with error trace]
```
```

Sources: [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_EN.yml:62-88](), [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_ZH.yml:62-88]()

## SHA256 Verification

For model-related issues, always verify file integrity using SHA256 checksums:

| Model Component | Verification Method |
|-----------------|---------------------|
| LoRA weights (`adapter_model.bin`) | Compare with value in SHA256.md |
| Tokenizer files | Compare with value in SHA256.md |
| Merged models | Compare with value in SHA256.md if possible |

### SHA256 Checking Commands

```bash
# On macOS
shasum -a 256 your-model-file

# On Linux
sha256sum your-model-file

# On Windows
certutil -hashfile your-model-file sha256
```

Sources: [SHA256.md:103-121]()

## Issue Handling Policies

1. **Duplicate Issues**: Will be closed with a reference to the existing issue
2. **Irrelevant Issues**: Will be closed as out of scope
3. **Incomplete Information**: May be marked for closure if additional information isn't provided
4. **Third-Party Tool Issues**: May be redirected to the appropriate repository
5. **Stale Issues**: Managed by stable-bot if inactive for an extended period

Sources: [README.md:310-315]()

---

# Page: Scripts Directory Structure

# Scripts Directory Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [SHA256.md](SHA256.md)
- [notebooks/gradio_web_demo.ipynb](notebooks/gradio_web_demo.ipynb)
- [pics/banner.png](pics/banner.png)
- [pics/models.png](pics/models.png)
- [pics/screencast.gif](pics/screencast.gif)
- [scripts/README.md](scripts/README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the scripts directory in the Chinese-LLaMA-Alpaca project repository. The scripts directory contains various tools and utilities for training, inference, model conversion, and deployment of Chinese LLaMA and Alpaca models. This document aims to help developers understand the organization of these scripts and how they relate to each other in the model development pipeline.

For information about model architecture and capabilities, see [Model Architecture](#1.1). For installation instructions, see [Installation and Setup](#1.2).

Sources: [scripts/README.md:1-56]()

## High-Level Structure Overview

The scripts directory is organized into several subdirectories, each serving a specific purpose in the model development and deployment workflow.

```mermaid
flowchart TD
    subgraph Scripts["scripts/ Directory"]
        direction TB
        
        training["training/
        Pre-training and Fine-tuning"]
        
        inference["inference/
        Model inference with transformers"]
        
        langchain["langchain/
        LangChain integration examples"]
        
        openai_server["openai_server_demo/
        OpenAI API compatible server"]
        
        merge_tokenizer["merge_tokenizer/
        Vocabulary expansion tools"]
        
        mergeScripts["Model Merging Scripts"]
        
        crawl["crawl_prompt.py
        Instruction data crawler"]
    end
    
    training --- run_pt["run_clm_pt_with_peft.py
    Pre-training script"]
    
    training --- run_sft["run_clm_sft_with_peft.py
    Instruction fine-tuning script"]
    
    inference --- inf_hf["inference_hf.py
    Hugging Face inference"]
    
    inference --- gradio["gradio_demo.py
    Web UI demo"]
    
    mergeScripts --- merge["merge_llama_with_chinese_lora.py
    Standard merging script"]
    
    mergeScripts --- merge_low["merge_llama_with_chinese_lora_low_mem.py
    Low memory merging script"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [scripts/README.md:1-56]()

## Training Scripts Directory

The `training/` directory contains scripts for pre-training the Chinese LLaMA model and performing supervised fine-tuning to create the Chinese Alpaca model.

```mermaid
flowchart LR
    subgraph training["training/ Directory"]
        run_pt["run_clm_pt_with_peft.py"]
        run_sft["run_clm_sft_with_peft.py"]
    end
    
    run_pt --> |"Pre-trains on<br>general corpus"| Base["Chinese-LLaMA<br>Base Model"]
    run_sft --> |"Fine-tunes with<br>instruction data"| Instruction["Chinese-Alpaca<br>Instruction Model"]
    
    Base --> run_sft
    
    subgraph Config["Configuration Files"]
        ds_config["DeepSpeed config"]
        lora_config["LoRA parameters<br>(rank, alpha, dropout)"]
    end
    
    Config --> run_pt
    Config --> run_sft
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

### Key Files

- **run_clm_pt_with_peft.py**: Used for pre-training Chinese LLaMA models with LoRA on general Chinese corpus
- **run_clm_sft_with_peft.py**: Used for instruction fine-tuning Chinese Alpaca models on instruction-following data

Both scripts use the Parameter-Efficient Fine-Tuning (PEFT) approach with LoRA (Low-Rank Adaptation) to efficiently train large language models with limited computational resources.

Sources: [scripts/README.md:3-13](), [README.md:235-239]()

## Inference Scripts Directory

The `inference/` directory contains scripts for performing inference with the trained models using the Hugging Face Transformers library.

```mermaid
flowchart TD
    subgraph inference["inference/ Directory"]
        inf_hf["inference_hf.py<br>Command-line inference"]
        gradio["gradio_demo.py<br>Web UI interface"]
    end
    
    subgraph Models["Model Types"]
        llama["Chinese-LLaMA<br>Base Models"]
        alpaca["Chinese-Alpaca<br>Instruction Models"]
    end
    
    Models --> inference
    
    inference --> |"--with_prompt flag<br>for Alpaca models"| Usage["Model Usage<br>(Generation, Completion)"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

### Key Files

- **inference_hf.py**: Command-line script for model inference using the Transformers library
  - Supports both Chinese-LLaMA and Chinese-Alpaca models
  - For Alpaca models, use the `--with_prompt` flag to format inputs correctly
  
- **gradio_demo.py**: Interactive web interface for interacting with models
  - Primarily designed for Chinese-Alpaca models
  - Supports multi-turn conversations

Sources: [scripts/README.md:16-19](), [README.md:106-112]()

## LangChain Integration Directory

The `langchain/` directory contains examples of integrating Chinese Alpaca models with the LangChain framework for building applications.

```mermaid
flowchart TD
    subgraph langchain["langchain/ Directory"]
        qa["Retrieval QA examples"]
        summarize["Summarization examples"]
    end
    
    alpaca["Chinese-Alpaca Models"] --> langchain
    documents["External Documents"] --> langchain
    
    langchain --> applications["LLM Applications<br>(QA systems, Document Analysis)"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

The examples demonstrate how to use Chinese Alpaca models with LangChain for tasks like retrieval-based question answering and text summarization.

Sources: [scripts/README.md:22-25](), [README.md:196-201]()

## OpenAI Server Demo Directory

The `openai_server_demo/` directory contains an implementation of an OpenAI-compatible API server that allows using Chinese LLaMA/Alpaca models with tools designed for OpenAI's APIs.

```mermaid
flowchart LR
    subgraph openai_server["openai_server_demo/ Directory"]
        server["openai_api_server.py"]
    end
    
    models["Chinese-LLaMA/Alpaca<br>Models"] --> openai_server
    
    openai_server --> |"OpenAI-compatible<br>API endpoints"| clients["API Clients<br>(ChatGPT-like interfaces)"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

This server implementation allows developers to use Chinese LLaMA/Alpaca models with tools and applications that are designed to work with the OpenAI API.

Sources: [scripts/README.md:28-31](), [README.md:199]()

## Merge Tokenizer Directory

The `merge_tokenizer/` directory contains utilities for expanding the vocabulary of the LLaMA tokenizer to better handle Chinese text.

```mermaid
flowchart LR
    subgraph merge_tokenizer["merge_tokenizer/ Directory"]
        merge_tok["merge_tokenizers.py"]
    end
    
    llama_tok["Original LLaMA<br>Tokenizer"] --> merge_tokenizer
    chinese_tok["Chinese<br>Vocabulary"] --> merge_tokenizer
    
    merge_tokenizer --> expanded_tok["Expanded Tokenizer<br>with Chinese Support"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

### Key Files

- **merge_tokenizers.py**: Script to expand the original LLaMA tokenizer vocabulary with additional Chinese tokens, improving efficiency for Chinese text encoding/decoding

Sources: [scripts/README.md:34-37](), [README.md:237]()

## Model Merging Scripts

The repository includes two scripts for merging LoRA weights with the base LLaMA model:

```mermaid
flowchart TD
    subgraph mergeScripts["Model Merging Scripts"]
        merge["merge_llama_with_chinese_lora.py"]
        merge_low["merge_llama_with_chinese_lora_low_mem.py"]
    end
    
    llama["Original LLaMA Model"] --> mergeScripts
    lora["Chinese LoRA Weights<br>(adapter_model.bin)"] --> mergeScripts
    
    mergeScripts --> |"PyTorch Format<br>(.pth)"| pytorch["PyTorch Model"]
    mergeScripts --> |"Transformers Format"| hf["Hugging Face Model"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

### Key Files

- **merge_llama_with_chinese_lora.py**: Standard script for merging LLaMA with Chinese LoRA weights
- **merge_llama_with_chinese_lora_low_mem.py**: Low-memory version of the merging script, recommended for users with limited computational resources

Sources: [scripts/README.md:40-49](), [README.md:169-174]()

## Data Collection Script

The repository includes a script for collecting instruction data for fine-tuning:

```mermaid
flowchart LR
    crawl["crawl_prompt.py"] --> |"Crawls and processes<br>instruction data"| instruction_data["Instruction Data<br>(e.g., alpaca_data_zh_51k.json)"]
    
    instruction_data --> sft["Instruction Fine-tuning<br>(run_clm_sft_with_peft.py)"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

### Key Files

- **crawl_prompt.py**: Script for crawling and processing instruction data used for fine-tuning Chinese Alpaca models

Sources: [scripts/README.md:52-55](), [README.md:239]()

## End-to-End Model Development Workflow

The following diagram illustrates the complete workflow from data preparation to model deployment using the scripts in the repository:

```mermaid
flowchart TD
    subgraph DataPrep["Data Preparation"]
        merge_tok["merge_tokenizer/merge_tokenizers.py<br>Vocabulary Expansion"]
        crawl["crawl_prompt.py<br>Instruction Data Collection"]
        general["General Chinese Corpus"]
    end
    
    subgraph Training["Model Training"]
        run_pt["training/run_clm_pt_with_peft.py<br>Pre-training"]
        run_sft["training/run_clm_sft_with_peft.py<br>Instruction Fine-tuning"]
    end
    
    subgraph Merging["Model Merging"]
        merge["merge_llama_with_chinese_lora.py or<br>merge_llama_with_chinese_lora_low_mem.py"]
    end
    
    subgraph Deployment["Model Deployment"]
        inf_hf["inference/inference_hf.py<br>Transformers Inference"]
        gradio["inference/gradio_demo.py<br>Web UI"]
        openai["openai_server_demo/openai_api_server.py<br>OpenAI API Server"]
        langchain["langchain/<br>LangChain Integration"]
    end
    
    llama["Original LLaMA"] --> merge_tok
    merge_tok --> general
    general --> run_pt
    
    crawl --> instruction_data["Instruction Data"]
    instruction_data --> run_sft
    
    run_pt --> chinese_llama["Chinese-LLaMA<br>LoRA Weights"]
    chinese_llama --> run_sft
    run_sft --> chinese_alpaca["Chinese-Alpaca<br>LoRA Weights"]
    
    llama --> merge
    chinese_llama --> merge
    chinese_alpaca --> merge
    
    merge --> complete_model["Complete Model"]
    complete_model --> Deployment
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

This workflow shows how the various scripts in the repository work together to create, train, merge, and deploy Chinese LLaMA and Alpaca models.

Sources: [README.md:20-31](), [README.md:235-239](), [README.md:169-184](), [README.md:188-201]()

## Model Types and Script Compatibility

The following table shows which scripts are compatible with different model types:

| Script | Chinese-LLaMA | Chinese-Alpaca |
|--------|---------------|---------------|
| training/run_clm_pt_with_peft.py | ✅ | ❌ |
| training/run_clm_sft_with_peft.py | ❌ | ✅ |
| inference/inference_hf.py | ✅ (no extra params) | ✅ (with --with_prompt) |
| inference/gradio_demo.py | ❌ | ✅ |
| langchain/ examples | ❌ | ✅ |
| openai_server_demo/openai_api_server.py | ✅ | ✅ |
| merge_llama_with_chinese_lora.py | ✅ | ✅ |
| merge_llama_with_chinese_lora_low_mem.py | ✅ | ✅ |

Sources: [README.md:93-109]()

## Script Configuration Relationships

The following diagram shows how different configuration files relate to the scripts:

```mermaid
flowchart TD
    subgraph ConfigFiles["Configuration Files"]
        ds_config["DeepSpeed config files"]
        lora_config["LoRA configuration<br>(rank, alpha, dropout)"]
        tokenizer["Tokenizer Files<br>(tokenizer.model, tokenizer_config.json)"]
    end
    
    subgraph ScriptOutputs["Script Outputs"]
        adapter_model["adapter_model.bin<br>LoRA Weights"]
        adapter_config["adapter_config.json<br>LoRA Configuration"]
        new_tokenizer["Updated Tokenizer Files"]
    end
    
    subgraph Scripts["Main Scripts"]
        run_pt["run_clm_pt_with_peft.py"]
        run_sft["run_clm_sft_with_peft.py"]
        merge["Model Merging Scripts"]
    end
    
    ds_config --> run_pt
    ds_config --> run_sft
    lora_config --> run_pt
    lora_config --> run_sft
    tokenizer --> run_pt
    tokenizer --> run_sft
    
    run_pt --> adapter_model
    run_pt --> adapter_config
    run_pt --> new_tokenizer
    run_sft --> adapter_model
    run_sft --> adapter_config
    
    adapter_model --> merge
    adapter_config --> merge
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

This diagram shows how configuration files are used by the training scripts and how the outputs of these scripts are used in the model merging process.

Sources: [README.md:135-142](), [README.md:235-239]()

## Verification and Model Integrity

The `SHA256.md` file in the repository contains SHA256 hashes for verifying the integrity of downloaded model files. Scripts involved in the model verification process include:

1. The model merging scripts, which should be used on verified original LLaMA models and LoRA weights
2. Inference scripts, which should be used with verified merged models

Proper verification ensures that models behave as expected during inference and deployment.

Sources: [SHA256.md:1-122](), [README.md:80-81]()