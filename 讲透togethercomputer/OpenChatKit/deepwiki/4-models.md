<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/OpenChatKit · page 4 Models · fetched 2026-12-02 -->

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/GPT-NeoXT-Chat-Base-20B.md](docs/GPT-NeoXT-Chat-Base-20B.md)

</details>



This document provides a technical overview of the language models supported in OpenChatKit. It details the specifications, architectures, and integration points of these models within the system. For information about training these models, see [Training System](#2), and for using these models for inference, see [Inference System](#3).

## Models Overview

OpenChatKit supports several different language models, ranging from 3B to 20B parameters, based on different architectures:

| Model | Parameters | Base Model | Architecture | Context Length | Training Data | License |
|-------|------------|------------|--------------|----------------|---------------|---------|
| GPT-NeoXT-Chat-Base-20B | 20B | GPT-NeoX-20B | GPT-NeoX | 2048 tokens | OIG | Apache 2.0 |
| Pythia-Chat-Base-7B | 7B | Pythia-6.9B-deduped | GPT-NeoX | 2048 tokens | OIG | Apache 2.0 |
| Llama-2-7B-32K | 7B | Llama-2-7B | Llama | 32K tokens | Multi-doc QA, BookSum | Modified Apache 2.0 |
| RedPajama-INCITE-Chat-3B | 3B | RedPajama-INCITE-3B | - | 2048 tokens | OIG | Apache 2.0 |

Sources: [README.md:3-11]()

## Model Details

### GPT-NeoXT-Chat-Base-20B

GPT-NeoXT-Chat-Base-20B is a 20B-parameter chat model fine-tuned from GPT-NeoX-20B. This model was trained on the OIG-43M dataset, which was created through collaboration between Together, LAION, and Ontocord.ai.

**Key Characteristics:**
- 20 billion parameters
- Based on GPT-NeoX architecture
- Instruction-tuned for chat applications
- Available on HuggingFace as `togethercomputer/GPT-NeoXT-Chat-Base-20B`

**Usage:**
```bash
python inference/bot.py --model togethercomputer/GPT-NeoXT-Chat-Base-20B
```

Sources: [README.md:6](), [docs/GPT-NeoXT-Chat-Base-20B.md:3](), [docs/GPT-NeoXT-Chat-Base-20B.md:61-64]()

### Pythia-Chat-Base-7B

Pythia-Chat-Base-7B is a 7B-parameter fine-tuned variant of EleutherAI's Pythia-6.9B-deduped model. Like the 20B model, it was also trained on the OIG dataset.

**Key Characteristics:**
- 7 billion parameters
- Based on GPT-NeoX architecture (Pythia variant)
- Instruction-tuned for chat applications
- Available on HuggingFace as `togethercomputer/Pythia-Chat-Base-7B`

**Usage:**
```bash
python inference/bot.py --model togethercomputer/Pythia-Chat-Base-7B
```

Sources: [README.md:8](), [README.md:38-42]()

### Llama-2-7B-32K

Llama-2-7B-32K is a 7B-parameter long-context model based on Llama-2-7B. Unlike the other models, it's specifically designed to handle longer contexts up to 32K tokens.

**Key Characteristics:**
- 7 billion parameters
- Based on Llama architecture
- Extended context length of 32K tokens
- Can be fine-tuned on multi-document QA and BookSum datasets

**Fine-tuning Examples:**
```bash
# For multi-document natural questions dataset
bash training/finetune_llama-2-7b-32k-mqa.sh

# For BookSum dataset
bash training/finetune_llama-2-7b-32k-booksum.sh
```

Sources: [README.md:7](), [README.md:112-140]()

### RedPajama-INCITE-Chat-3B

RedPajama-INCITE-Chat-3B is a 3B-parameter chat model based on RedPajama-INCITE-3B. It is the smallest model in the OpenChatKit suite.

**Key Characteristics:**
- 3 billion parameters
- Instruction-tuned for chat applications
- Smaller and faster than other models in the suite
- Apache 2.0 license

Sources: [README.md:4]()

## Model Architectures

OpenChatKit supports two primary model architectures: GPT-NeoX and Llama. Each has distinct characteristics and implementation details.

### Architecture Comparison Diagram

```mermaid
graph TD
    subgraph "Model Architectures in OpenChatKit"
        subgraph "GPT-NeoX Architecture"
            GNInput["Input Tokens"] --> GNEmbed["Token Embeddings"]
            GNEmbed --> GNTrans["Transformer Layers"]
            GNTrans --> GNLM["Language Model Head"]
            GNLM --> GNOutput["Output Tokens"]
            
            subgraph "GPT-NeoX Layer"
                GNLayerNorm1["LayerNorm"] --> GNAttn["Parallel Attention"]
                GNLayerNorm1 --> GNMLP["Parallel MLP"]
                GNAttn --> GNAdd1["Add"]
                GNMLP --> GNAdd1
                GNAdd1 --> GNLayerNorm2["LayerNorm"]
            end
        end
        
        subgraph "Llama Architecture"
            LInput["Input Tokens"] --> LEmbed["Token Embeddings"]
            LEmbed --> LTrans["Transformer Layers"]
            LTrans --> LLM["Language Model Head"]
            LLM --> LOutput["Output Tokens"]
            
            subgraph "Llama Layer"
                LRMSNorm1["RMSNorm"] --> LAttn["Self Attention"]
                LAttn --> LAdd1["Add"]
                LAdd1 --> LRMSNorm2["RMSNorm"]
                LRMSNorm2 --> LFFN["Feed Forward Network"]
                LFFN --> LAdd2["Add"]
            end
        end
    end

    ModelMapping["Models:
    - GPT-NeoX: GPT-NeoXT-Chat-Base-20B, Pythia-Chat-Base-7B
    - Llama: Llama-2-7B-32K"]
```

Sources: Model architecture based on standard implementations and repository structure

## Model Implementation and Integration

This diagram illustrates how models are implemented and integrated within the OpenChatKit codebase:

```mermaid
flowchart TD
    subgraph "Code Organization"
        ModuleFiles["Module Files:
        - hf_gptneox_modules.py
        - llama_modules.py"]
        
        BaseClasses["Base Classes:
        - GPTNeoXForCausalLM
        - LlamaForCausalLM"]
        
        ModelIntegration["Model Integration:
        - dist_clm_train.py (Training)
        - chat_model.py (Inference)"]
    end
    
    subgraph "Model Lifecycle"
        PretrainedDownload["Download Pretrained:
        - pretrained/*/prepare.py"]
        
        Finetuning["Fine-tuning:
        - finetune_*.sh scripts"]
        
        Checkpoint["Checkpointing:
        - save_checkpoint()
        - load_checkpoint()"]
        
        Conversion["Conversion:
        - convert_to_hf_gptneox.py
        - convert_to_hf_llama.py"]
        
        Inference["Inference:
        - ChatModel class
        - bot.py"]
    end
    
    ModuleFiles --> BaseClasses
    BaseClasses --> ModelIntegration
    
    PretrainedDownload --> Finetuning
    Finetuning --> Checkpoint
    Checkpoint --> Conversion
    Conversion --> Inference
```

Sources: [README.md:5-11](), [README.md:151-162]()

## Model Format Conversion

During training, OpenChatKit uses its own checkpoint format optimized for distributed training. For inference, these checkpoints must be converted to HuggingFace format.

### Converting GPT-NeoX Models

For GPT-NeoX-based models (GPT-NeoXT-Chat-Base-20B, Pythia-Chat-Base-7B):

```bash
python tools/convert_to_hf_gptneox.py \
    --config-name EleutherAI/pythia-6.9b-deduped \
    --ckpt-path model_ckpts/Pythia-Chat-Base-7B/checkpoint_100 \
    --save-path huggingface_models/Pythia-Chat-Base-7B \
    --n-stages 4 \
    --n-layer-per-stage 8 \
    --fp16
```

### Converting Llama Models

For Llama-based models (Llama-2-7B-32K):

```bash
python tools/convert_to_hf_llama.py \
    --config-name togethercomputer/Llama-2-7B-32K-beta \
    --ckpt-path model_ckpts/llama-2-7b-32k-mqa/checkpoint_10 \
    --save-path huggingface_models/llama-2-7b-32k-mqa \
    --n-stages 4 \
    --n-layer-per-stage 8 \
    --fp16
```

Sources: [README.md:151-162](), [docs/GPT-NeoXT-Chat-Base-20B.md:129-152]()

## Model Loading and Usage

The primary interface for using models in OpenChatKit is through the inference system. The `ChatModel` class handles model loading, device allocation, and generation.

### Simplified Model Loading Flow

```mermaid
flowchart LR
    subgraph "ChatModel Initialization"
        ModelPath["Model Path"] --> LoadModel["load_model()"]
        LoadModel --> DeviceAllocation["allocate_to_devices()"]
        DeviceAllocation --> PrepGeneration["prepare_for_generation()"]
    end
    
    subgraph "Model Usage"
        Query["User Query"] --> TokenizeInput["Tokenize Input"]
        TokenizeInput --> Generate["model.generate()"]
        Generate --> TokenizeOutput["Decode Tokens"]
        TokenizeOutput --> Response["Model Response"]
    end
    
    PrepGeneration --> Query
```

Sources: [README.md:80-103](), [README.md:227-240]()

## Using Models for Inference

Once a model has been converted to HuggingFace format, it can be used for inference through the OpenChatKit shell interface:

```bash
# Using a local model
python inference/bot.py --model huggingface_models/Pythia-Chat-Base-7B

# Using a model from HuggingFace
python inference/bot.py --model togethercomputer/GPT-NeoXT-Chat-Base-20B

# Using a model with retrieval augmentation
python inference/bot.py --model togethercomputer/GPT-NeoXT-Chat-Base-20B --retrieval
```

For more details on inference options and capabilities, see the [Inference System](#3) page.

Sources: [README.md:80-103](), [README.md:227-240](), [README.md:279-312]()

---

