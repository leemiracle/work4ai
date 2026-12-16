<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/TinyChatEngine · page 3 Supported Models · fetched 2026-11-22 -->

# Supported Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llm/include/model.h](llm/include/model.h)

</details>



## Overview

This page provides a comprehensive overview of the language models (LLMs) and vision-language models (VLMs) supported by TinyChatEngine. TinyChatEngine is designed to enable efficient on-device inference across a variety of hardware platforms through model compression techniques like SmoothQuant and AWQ (Activation-aware Weight Quantization).

For information about model quantization techniques, see [Model Quantization](#4). For details on how to download pre-trained models, see [Model Download](#2.2).

## Model Family Overview

TinyChatEngine supports a diverse range of model architectures, each with specific configurations and capabilities. Below is a hierarchical view of the supported model families:

```mermaid
graph TD
    subgraph "TinyChatEngine Model Support"
        LLM["Language Models (LLMs)"]
        VLM["Vision-Language Models (VLMs)"]
        
        LLM --> LLaMA["LLaMA Models"]
        LLM --> OPT["OPT Models"]
        LLM --> GPT["GPT Models"]
        LLM --> Mistral["Mistral Models"]
        
        LLaMA --> LLaMA2["LLaMA-2 7B/13B"]
        LLaMA --> LLaMA3["LLaMA-3 8B"]
        LLaMA --> CodeLLaMA["CodeLLaMA 7B/13B"]
        
        GPT --> SC["StarCoder 15.5B"]
        
        OPT --> OPT125m["OPT-125M"]
        OPT --> OPT1_3B["OPT-1.3B"]
        OPT --> OPT6_7B["OPT-6.7B"]
        
        VLM --> LLaVA["LLaVA Models"]
        VLM --> VILA["VILA Models"]
        
        LLaVA --> LLaVA7B["LLaVA-v1.5 7B"]
        LLaVA --> LLaVA13B["LLaVA-v1.5 13B"]
        
        VILA --> VILA2_7B["VILA 2.7B"]
        VILA --> VILA7B["VILA 7B"]
        VILA --> VILA13B["VILA 13B"]
        VILA --> VILA1_5_8B["VILA-1.5 8B"]
    end
```

Sources: [README.md:238-500](), [llm/include/model.h:65-65]()

## Model Configurations

Each model in TinyChatEngine has specific architectural parameters defined in the codebase. The table below outlines the key parameters for each supported model:

| Model | Heads | KV Heads | Layers | Embedding Dim | Hidden Dim | Vocab Size |
|-------|-------|----------|--------|---------------|------------|------------|
| OPT-125M | 12 | 12 | 12 | 768 | 3072 | 50272 |
| OPT-1.3B | 32 | 32 | 24 | 2048 | 8192 | 50272 |
| OPT-6.7B | 32 | 32 | 32 | 4096 | 16384 | 50272 |
| LLaMA-7B | 32 | 32 | 32 | 4096 | 11008 | 32000 |
| LLaMA-13B | 40 | 40 | 40 | 5120 | 13824 | 32000 |
| CodeLLaMA-7B | 32 | 32 | 32 | 4096 | 11008 | 32016 |
| CodeLLaMA-13B | 40 | 40 | 40 | 5120 | 13824 | 32016 |
| StarCoder-15.5B | 48 | 40 | 40 | 6144 | 24576 | 49152 |
| Mistral-7B | 32 | 8 | 32 | 4096 | 14336 | 32000 |
| LLaMA-3-8B | 32 | 8 | 32 | 4096 | 14336 | 128256 |
| LLaVA-7B | 32 | 32 | 32 | 4096 | 11008 | 32000 |
| LLaVA-13B | 40 | 40 | 40 | 5120 | 13824 | 32000 |
| VILA-2.7B | 20 | 20 | 32 | 2560 | 6912 | 32000 |
| VILA-7B | 32 | 32 | 32 | 4096 | 11008 | 32000 |
| VILA-13B | 40 | 40 | 40 | 5120 | 13824 | 32000 |

Sources: [llm/include/model.h:68-84](), [llm/include/model.h:5-63]()

## Model Architecture Implementations

Below is a diagram showing how the model implementations in TinyChatEngine relate to the corresponding model classes:

```mermaid
graph TD
    subgraph "Model Base Classes"
        MC["model_config"]
    end
    
    subgraph "Model Types"
        LLaMAModel["LLaMA Models"]
        OPTModel["OPT Models"]
        GPTBCModel["GPTBigCode Models"]
        MistralModel["Mistral Models"]
        VLModel["Vision-Language Models"]
    end
    
    subgraph "Attention Mechanisms"
        LLaMA_Attn["LlamaAttention"]
        OPT_Attn["OPTAttention"]
        GPTBC_Attn["GPTBigCodeAttention"]
        Mistral_Attn["MistralAttention"]
        VL_Attn["VLMAttention"]
    end
    
    subgraph "Generation Logic"
        LLaMAGen["LLaMAGenerate"]
        LLaMA3Gen["LLaMA3Generate"] 
        OPTGen["OPTGenerate"]
        GPTBCGen["GPTBigCodeGenerate"]
        MistralGen["MistralGenerate"]
        LLaVAGen["LLaVAGenerate"]
        VILAGen["VILAGenerate"]
    end
    
    MC --> LLaMAModel & OPTModel & GPTBCModel & MistralModel & VLModel
    
    LLaMAModel --> LLaMA_Attn
    OPTModel --> OPT_Attn
    GPTBCModel --> GPTBC_Attn
    MistralModel --> Mistral_Attn
    VLModel --> VL_Attn
    
    LLaMA_Attn --> LLaMAGen & LLaMA3Gen
    OPT_Attn --> OPTGen
    GPTBC_Attn --> GPTBCGen
    Mistral_Attn --> MistralGen
    VL_Attn --> LLaVAGen & VILAGen
```

Sources: [README.md:21-35]()

## Language Models (LLMs)

TinyChatEngine supports several families of language models, each with specific architectural characteristics:

### LLaMA Models

The TinyChatEngine supports several variants of LLaMA models:

1. **LLaMA-2 (7B/13B)**
   - Chat-optimized versions of LLaMA-2 models
   - Based on the decoder-only transformer architecture
   - Uses RMSNorm (epsilon: 1e-6)

2. **LLaMA-3 (8B)**
   - Latest LLaMA model version
   - Uses grouped-query attention (GQA) with 32 heads and 8 KV heads
   - Larger vocabulary size (128,256 tokens)
   - Uses RMSNorm (epsilon: 1e-5)

3. **CodeLLaMA (7B/13B)**
   - Specialized for code generation tasks
   - Slightly modified vocabulary size (32,016 tokens)
   - Uses RMSNorm (epsilon: 1e-5)

Sources: [llm/include/model.h:71-74](), [llm/include/model.h:83-83](), [README.md:100-111]()

### OPT Models

OPT (Open Pre-trained Transformer) models supported:

1. **OPT-125M**
   - Smallest OPT model (768 dimensions, 12 layers)
   - 50,272 vocabulary size

2. **OPT-1.3B**
   - Medium-sized OPT model (2048 dimensions, 24 layers)

3. **OPT-6.7B**
   - Largest supported OPT model (4096 dimensions, 32 layers)

Sources: [llm/include/model.h:68-70](), [README.md:476-498]()

### GPTBigCode Models

TinyChatEngine supports:

1. **StarCoder (15.5B)**
   - Largest supported model in the library (6144 dimensions)
   - Specialized for code generation
   - 48 attention heads with 40 layers
   - Vocabulary size of 49,152 tokens

Sources: [llm/include/model.h:75-75](), [README.md:412-426]()

### Mistral Models

TinyChatEngine supports:

1. **Mistral-7B-Instruct-v0.2**
   - Uses sliding window attention with efficient KV cache
   - Implements grouped-query attention (GQA)
   - 32 attention heads but only 8 KV heads
   - 32 layers with 4096 embedding dimension

Sources: [llm/include/model.h:82-82](), [README.md:348-362]()

## Vision-Language Models (VLMs)

TinyChatEngine also supports multimodal models that can process both images and text:

### LLaVA Models

1. **LLaVA-v1.5 (7B/13B)**
   - Uses CLIP ViT-Large for vision encoding
   - Based on LLaMA architecture for the language part
   - Vision encoder has 336x336 image size, 14x14 patch size
   - Projection dimension of 768 and multimodal projection dimension of 4096

Sources: [llm/include/model.h:76-77](), [llm/include/model.h:81-81](), [README.md:393-410]()

### VILA Models

1. **VILA (2.7B/7B/13B/1.5-8B)**
   - Enhanced vision-language model architecture
   - Uses CLIP ViT-Large vision encoder (same as LLaVA)
   - Matches corresponding LLaMA dimensions for the language part
   - Improved vision-language alignment capabilities

Sources: [llm/include/model.h:78-80](), [README.md:363-378]()

## Precision Formats and Quantization

TinyChatEngine supports multiple precision formats for efficient inference:

```mermaid
graph TD
    subgraph "Precision Formats"
        FP32["FP32 (Full Precision)"]
        INT8["INT8/QINT8 (SmoothQuant)"]
        INT4["INT4 (AWQ)"]
    end
    
    subgraph "Hardware Targets"
        x86["x86 CPUs (Intel/AMD)"]
        ARM["ARM CPUs (Apple M1/M2, RPi)"]
        CUDA["NVIDIA GPUs"]
        Metal["Apple Metal"]
    end
    
    FP32 --> x86 & ARM & CUDA & Metal
    INT8 --> x86 & ARM
    INT4 --> x86 & ARM & CUDA
    
    subgraph "Quantization Variants"
        QM_x86["QM_x86 (256-bit SIMD)"]
        QM_ARM["QM_ARM (128-bit SIMD)"]
        QM_CUDA["QM_CUDA (GPU)"]
        QM_METAL["QM_METAL (Metal)"]
    end
    
    x86 --- QM_x86
    ARM --- QM_ARM
    CUDA --- QM_CUDA
    Metal --- QM_METAL
```

Sources: [README.md:66-66](), [README.md:219-232](), [README.md:207-215]()

### Precision Support Matrix

The table below outlines the precision formats supported for different hardware targets:

| Precision | x86 (Intel/AMD) | ARM (Apple M1/M2 & RPi) | Nvidia GPU | Apple Metal |
|-----------|-----------------|--------------------------|------------|-------------|
| FP32      | ✅              | ✅                      |            | ✅          |
| W4A16     |                 |                          | ✅         |            |
| W4A32     | ✅              | ✅                      |            |            |
| W4A8      | ✅              | ✅                      |            |            |
| W8A8      | ✅              | ✅                      |            |            |

Sources: [README.md:207-215]()

## Model Zoo and Availability

TinyChatEngine provides a model zoo with pre-quantized models ready for deployment. These models can be downloaded using the provided scripts:

```bash
python tools/download_model.py --model <MODEL_ID> --QM <QUANTIZATION_METHOD>
```

Where:
- `<MODEL_ID>` is the model identifier (e.g., `LLaMA2_7B_chat_awq_int4`)
- `<QUANTIZATION_METHOD>` is the hardware-specific quantization (e.g., `QM_x86`, `QM_ARM`, `QM_CUDA`)

The model zoo includes multiple combinations of models and precision formats:

| Model Family | FP32 | INT8/QINT8 | INT4/AWQ |
|--------------|------|------------|----------|
| LLaMA-3      | ✅   |            | ✅      |
| LLaMA-2      | ✅   |            | ✅      |
| CodeLLaMA    | ✅   |            | ✅      |
| Mistral      | ✅   |            | ✅      |
| StarCoder    | ✅   |            | ✅      |
| OPT          | ✅   | ✅         | ✅      |
| LLaVA        | ✅   |            | ✅      |
| VILA         | ✅   |            | ✅      |

Sources: [README.md:235-516]()

## Hardware Compatibility

Different models and quantization techniques are optimized for specific hardware platforms:

1. **x86 CPUs (Intel/AMD)**
   - Optimized for 256-bit SIMD operations
   - All models support FP32 and INT4 (AWQ)
   - OPT models additionally support INT8 (SmoothQuant)

2. **ARM CPUs (Apple M1/M2, Raspberry Pi)**
   - Optimized for 128-bit SIMD operations
   - All models support FP32 and INT4 (AWQ)
   - OPT models additionally support INT8 (SmoothQuant)

3. **NVIDIA GPUs**
   - Optimized for CUDA operations
   - Select models support W4A16 quantization

4. **Apple Metal**
   - Support for Apple GPUs via Metal framework
   - Currently limited to specific models and precisions

Sources: [README.md:30-33](), [README.md:207-215](), [README.md:225-231]()

---

