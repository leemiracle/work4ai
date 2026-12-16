<!-- source: DeepWiki mcp.deepwiki.com · repo ymcui/Chinese-LLaMA-Alpaca · page 1 Overview · fetched 2026-11-19 -->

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

