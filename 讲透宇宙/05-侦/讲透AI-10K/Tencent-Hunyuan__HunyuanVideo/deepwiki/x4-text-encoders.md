<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/HunyuanVideo · extra page Text Encoders · fetched 2026-11-19 -->

# Text Encoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ckpts/README.md](ckpts/README.md)
- [hyvideo/utils/preprocess_text_encoder_tokenizer_utils.py](hyvideo/utils/preprocess_text_encoder_tokenizer_utils.py)

</details>



## Purpose and Scope

This document details the dual text encoder architecture used in HunyuanVideo for conditioning video generation. HunyuanVideo employs two complementary text encoders: a Multimodal Large Language Model (MLLM) and CLIP, which work together to provide rich semantic guidance for the diffusion transformer. This page covers the architecture, preprocessing requirements, and integration of both encoders into the video generation pipeline.

For information about the diffusion transformer that consumes these text embeddings, see [Diffusion Transformer](#2.1.3). For prompt enhancement before text encoding, see [Prompt Rewrite Model](#2.1.4).

---

## Architecture Overview

HunyuanVideo uses a **dual text encoder architecture** that combines an MLLM-based encoder with CLIP to capture both detailed semantic information and general text-image alignment. This design departs from traditional approaches (CLIP + T5-XXL) used in other text-to-video models.

```mermaid
graph TB
    subgraph "Text Encoding Pipeline"
        UserPrompt["User Text Prompt"]
        
        subgraph "MLLM Encoder Path"
            MLLM["llava-llama-3-8b<br/>Decoder-Only MLLM"]
            TokenRefiner["SingleTokenRefiner<br/>Bidirectional refinement"]
            MLLMEmbed["MLLM Embeddings<br/>4096 dimensions"]
        end
        
        subgraph "CLIP Encoder Path"
            CLIP["clip-vit-large-patch14<br/>OpenAI CLIP"]
            CLIPEmbed["CLIP Embeddings<br/>768 dimensions"]
        end
        
        Transformer["HYVideoDiffusionTransformer<br/>Text conditioning"]
    end
    
    UserPrompt --> MLLM
    UserPrompt --> CLIP
    MLLM --> TokenRefiner
    TokenRefiner --> MLLMEmbed
    CLIP --> CLIPEmbed
    MLLMEmbed --> Transformer
    CLIPEmbed --> Transformer
```

**Dual Text Encoder System Architecture**

The MLLM encoder provides detailed semantic understanding through a decoder-only architecture with 4096-dimensional embeddings, enhanced by a bidirectional token refiner. CLIP provides complementary 768-dimensional embeddings that ensure general text-video alignment. Both embedding streams feed into the diffusion transformer for multimodal conditioning.

Sources: [README.md:163-169](), [README.md:138-148]()

---

## MLLM Text Encoder

### Design Rationale

HunyuanVideo uses a pre-trained Multimodal Large Language Model with a **decoder-only structure** as its primary text encoder, offering several advantages over traditional CLIP + T5-XXL architectures:

| **Advantage** | **Description** |
|---------------|-----------------|
| **Better Image-Text Alignment** | MLLM undergoes visual instruction finetuning, achieving superior image-text alignment in feature space compared to T5-XXL, reducing difficulty in instruction following for diffusion models |
| **Superior Detail Description** | Demonstrates better ability in image detail description and complex reasoning compared to CLIP |
| **Zero-Shot Learning** | Can act as a zero-shot learner by following system instructions prepended to user prompts, helping text features focus on key information |
| **Causal Attention** | Uses causal (decoder-only) attention mechanism, which differs from T5-XXL's bidirectional attention |

Sources: [README.md:163-169]()

### Model Architecture

The MLLM encoder is based on **llava-llama-3-8b-v1_1-transformers**, a LLaVA model built on LLaMA-3-8B:

```mermaid
graph LR
    subgraph "MLLM Processing Chain"
        Input["Text Prompt"]
        
        subgraph "llava-llama-3-8b"
            Tokenizer["LLaMA-3 Tokenizer"]
            LangModel["Language Model<br/>LLaMA-3-8B base<br/>Decoder-only"]
            CausalAttn["Causal Attention<br/>Unidirectional"]
        end
        
        InitEmbed["Initial Embeddings<br/>4096-dim<br/>Causal features"]
        
        Refiner["SingleTokenRefiner<br/>Bidirectional enhancement"]
        
        FinalEmbed["Final Embeddings<br/>4096-dim<br/>Enhanced features"]
    end
    
    Input --> Tokenizer
    Tokenizer --> LangModel
    LangModel --> CausalAttn
    CausalAttn --> InitEmbed
    InitEmbed --> Refiner
    Refiner --> FinalEmbed
```

**MLLM Encoder Processing Flow**

Sources: [README.md:163-169](), [ckpts/README.md:63-76]()

### Token Refiner

Since the MLLM uses **causal attention** (unidirectional) while T5-XXL traditionally uses **bidirectional attention** that produces better text guidance for diffusion models, HunyuanVideo introduces a **bidirectional token refiner** (`SingleTokenRefiner`) to enhance the text features:

**Purpose**: Compensate for the unidirectional nature of causal attention by applying bidirectional refinement to MLLM outputs, improving text conditioning quality for the diffusion process.

**Integration**: The token refiner is part of the text projection layers in the transformer and processes MLLM embeddings before they enter the main transformer blocks.

Sources: [README.md:163-169]()

### Model Source and Preprocessing

#### Downloading the MLLM Model

The MLLM model is downloaded from HuggingFace:

```bash
cd HunyuanVideo/ckpts
huggingface-cli download xtuner/llava-llama-3-8b-v1_1-transformers \
    --local-dir ./llava-llama-3-8b-v1_1-transformers
```

**Model Details**:
- **Provider**: xtuner (Xtuner project)
- **Base Model**: llava-llama-3-8b-v1_1-transformers
- **Size**: ~8B parameters
- **Format**: HuggingFace Transformers format

Sources: [ckpts/README.md:63-76]()

#### Preprocessing for Memory Efficiency

To save GPU memory during model loading, the language model components are **separated from the full LLaVA model** using [hyvideo/utils/preprocess_text_encoder_tokenizer_utils.py:9-24]():

```bash
cd HunyuanVideo
python hyvideo/utils/preprocess_text_encoder_tokenizer_utils.py \
    --input_dir ckpts/llava-llama-3-8b-v1_1-transformers \
    --output_dir ckpts/text_encoder
```

**Preprocessing Operation**:
1. Loads the full `LlavaForConditionalGeneration` model
2. Extracts only the `language_model` component (LLaMA-3-8B)
3. Extracts the `tokenizer` component
4. Saves both to the `text_encoder` directory

This separation allows loading only the necessary language model components without the full multimodal LLaVA architecture, reducing GPU memory requirements during inference.

**File Structure After Preprocessing**:
```
ckpts/
├── llava-llama-3-8b-v1_1-transformers/  # Full model (source)
└── text_encoder/                         # Extracted components (used in inference)
    ├── config.json
    ├── tokenizer.json
    ├── tokenizer_config.json
    └── model weights...
```

Sources: [hyvideo/utils/preprocess_text_encoder_tokenizer_utils.py:9-24](), [ckpts/README.md:72-76]()

---

## CLIP Text Encoder

### Model Architecture

HunyuanVideo uses **clip-vit-large-patch14** from OpenAI as a secondary text encoder:

| **Specification** | **Value** |
|-------------------|-----------|
| **Model** | clip-vit-large-patch14 |
| **Provider** | OpenAI |
| **Output Dimensions** | 768 |
| **Architecture** | Vision Transformer (ViT) encoder |
| **Attention Type** | Bidirectional |

**Role**: Provides complementary text embeddings with general text-image alignment capabilities. While the MLLM encoder captures detailed semantic information, CLIP provides broader alignment and acts as a stabilizing conditioning signal.

Sources: [README.md:163-169](), [ckpts/README.md:78-85]()

### Downloading the CLIP Model

```bash
cd HunyuanVideo/ckpts
huggingface-cli download openai/clip-vit-large-patch14 \
    --local-dir ./text_encoder_2
```

**Note**: CLIP is stored in the `text_encoder_2` directory to distinguish it from the MLLM encoder in `text_encoder`.

Sources: [ckpts/README.md:78-85]()

---

## Integration with Pipeline

### Text Encoding in the Generation Pipeline

```mermaid
graph TB
    subgraph "Input Stage"
        Prompt["User Prompt<br/>Raw text input"]
    end
    
    subgraph "Text Encoding Stage"
        TE1["text_encoder<br/>llava-llama-3-8b<br/>Directory: ckpts/text_encoder"]
        TE2["text_encoder_2<br/>clip-vit-large-patch14<br/>Directory: ckpts/text_encoder_2"]
        
        Proc1["Token processing<br/>Causal attention"]
        Proc2["CLIP processing<br/>Bidirectional attention"]
        
        Refine["SingleTokenRefiner<br/>Bidirectional enhancement"]
        
        Emb1["MLLM embeddings<br/>4096-dim"]
        Emb2["CLIP embeddings<br/>768-dim"]
    end
    
    subgraph "Transformer Stage"
        TextProj["TextProjection<br/>Embedding layers"]
        
        DualStream["MMDoubleStreamBlock ×20<br/>Separate text/video processing"]
        
        SingleStream["MMSingleStreamBlock ×40<br/>Concatenated processing"]
        
        FinalLayer["FinalLayer<br/>Output latent"]
    end
    
    Prompt --> TE1
    Prompt --> TE2
    
    TE1 --> Proc1
    Proc1 --> Refine
    Refine --> Emb1
    
    TE2 --> Proc2
    Proc2 --> Emb2
    
    Emb1 --> TextProj
    Emb2 --> TextProj
    
    TextProj --> DualStream
    DualStream --> SingleStream
    SingleStream --> FinalLayer
```

**Text Encoder Integration in HunyuanVideoPipeline**

Both text encoders process the same user prompt independently. The MLLM path includes additional token refinement, while CLIP provides direct embeddings. The `TextProjection` layer combines and projects these embeddings before they enter the dual-stream transformer blocks.

Sources: [README.md:138-169]()

### Configuration Parameters

The text encoders are configured through the pipeline configuration system:

| **Parameter** | **Default Location** | **Description** |
|---------------|---------------------|-----------------|
| `--text-encoder` | `ckpts/text_encoder` | Path to preprocessed MLLM language model and tokenizer |
| `--text-encoder-2` | `ckpts/text_encoder_2` | Path to CLIP model |

**Model Loading**: Both encoders are loaded by the `HunyuanVideoPipeline` during initialization. The pipeline handles tokenization, encoding, and embedding projection for both models.

Sources: [ckpts/README.md:1-17]()

---

## Checkpoint Directory Structure

```
ckpts/
├── text_encoder/                          # MLLM (llava-llama-3-8b)
│   ├── config.json                        # Language model config
│   ├── tokenizer.json                     # Tokenizer vocabulary
│   ├── tokenizer_config.json              # Tokenizer configuration
│   ├── generation_config.json             # Generation parameters
│   └── pytorch_model*.bin                 # Model weights
│
├── text_encoder_2/                        # CLIP (clip-vit-large-patch14)
│   ├── config.json                        # CLIP config
│   ├── preprocessor_config.json           # Preprocessing config
│   ├── tokenizer.json                     # CLIP tokenizer
│   ├── vocab.json                         # Vocabulary
│   └── pytorch_model.bin                  # Model weights
│
└── llava-llama-3-8b-v1_1-transformers/   # Full LLaVA model (optional, for preprocessing)
    └── (complete multimodal model files)
```

**Note**: The `llava-llama-3-8b-v1_1-transformers` directory is only needed during preprocessing. After running the preprocessing script, only the `text_encoder` directory is required for inference.

Sources: [ckpts/README.md:1-86]()

---

## Memory Considerations

### Text Encoder Memory Usage

Both text encoders are loaded into GPU memory during inference. For memory optimization:

1. **CPU Offload**: Use `--use-cpu-offload` flag to move text encoders to CPU when not actively encoding
2. **Preprocessing**: The MLLM preprocessing step reduces memory by loading only the language model (not the full multimodal model)
3. **Precision**: Text encoders can be loaded in lower precision (fp16/bf16) for additional memory savings

### Multi-GPU Distribution

When using xDiT for multi-GPU inference, text encoders typically remain on the primary GPU since:
- Text encoding happens once per generation (not repeated per denoising step)
- The bulk of computation and parallelization occurs in the transformer blocks
- Distributing text encoders would add communication overhead without significant benefit

Sources: [README.md:221-235](), [README.md:363-443]()

---

## Summary

The dual text encoder architecture in HunyuanVideo combines:

1. **MLLM Encoder** (llava-llama-3-8b): Provides detailed semantic understanding through a decoder-only architecture with 4096-dimensional embeddings, enhanced by bidirectional token refinement
2. **CLIP Encoder** (clip-vit-large-patch14): Provides complementary 768-dimensional embeddings for general text-video alignment

This design enables superior text-video alignment compared to traditional CLIP + T5-XXL approaches, with particular strengths in detailed instruction following and complex reasoning. The preprocessing step optimizes memory usage by extracting only the necessary language model components from the full LLaVA architecture.

Sources: [README.md:163-169](), [ckpts/README.md:59-86]()

---

