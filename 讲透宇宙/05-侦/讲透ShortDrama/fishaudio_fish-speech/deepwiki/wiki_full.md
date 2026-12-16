# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/README.ja.md
- docs/en/index.md
- docs/zh/index.md

</details>



## Purpose and Scope

Fish Audio S2 is a state-of-the-art text-to-speech (TTS) system that generates natural, emotionally expressive speech from text input. This page provides a high-level overview of the system architecture, key features, and capabilities. For detailed information about specific subsystems, refer to the following pages:

- System architecture details: [System Architecture](#1.1)
- Installation instructions: [Installation and Setup](#2)
- Core model components: [Core Components](#3)
- Usage guides: [Usage Guide](#4)
- User interfaces: [User Interfaces](#5)
- Advanced features: [Advanced Topics](#6)

**Sources:** [README.md:1-194](), [docs/en/index.md:1-192]()

## What is Fish Audio S2?

Fish Audio S2 is a neural text-to-speech system developed by Fish Audio that combines a Dual-Autoregressive transformer architecture with reinforcement learning alignment to produce high-quality speech synthesis. The system was trained on over 10 million hours of audio data across more than 80 languages and achieves state-of-the-art performance on multiple benchmarks, including Seed-TTS Eval and EmergentTTS-Eval. [README.md:73-81](), [docs/zh/index.md:71-78]()

Key technical characteristics:
- **Model Size:** 4B parameters (Slow AR) + 400M parameters (Fast AR) [README.md:86-88](), [README.md:120-122]()
- **Training Data:** 10M+ hours, 80+ languages [README.md:76-77]()
- **Audio Codec:** 10-codebook RVQ at ~21 Hz frame rate [README.md:118-122]()
- **Alignment:** Group Relative Policy Optimization (GRPO) [README.md:126-130]()

**Sources:** [README.md:73-89](), [docs/zh/index.md:71-86]()

## System Architecture Overview

The following diagram bridges the high-level system concepts with the specific code entities found in the repository.

```mermaid
graph TB
    subgraph "User Interfaces & Entry Points"
        CLI["Command Line Tools<br/>tools/llama/generate.py"]
        WebUI["Gradio WebUI<br/>tools/webui.py"]
        API["REST API Server<br/>tools/api_server.py"]
    end
    
    subgraph "Core Model Space"
        DualAR["DualARTransformer<br/>fish_speech/models/text2semantic/"]
        SlowAR["Slow AR Path<br/>Predicts Semantic Codebook 0"]
        FastAR["Fast AR Path<br/>Predicts Residual Codebooks 1-9"]
        DualAR --> SlowAR
        DualAR --> FastAR
    end
    
    subgraph "Acoustic & Text Space"
        Tokenizer["FishTokenizer<br/>fish_speech/tokenizer.py"]
        DAC["VQGAN / DAC Codec<br/>fish_speech/models/vqgan/"]
    end
    
    subgraph "Data & Persistence"
        Checkpoints["checkpoints/<br/>Model Weights"]
        References["references/<br/>Voice Samples"]
        Dataset["VQGANDataset / Protobuf Shards<br/>tools/llama/build_dataset.py"]
    end
    
    CLI --> Tokenizer
    WebUI --> Tokenizer
    API --> Tokenizer
    
    Tokenizer --> DualAR
    DualAR --> DAC
    
    DualAR -.loads.-> Checkpoints
    DAC -.loads.-> Checkpoints
    WebUI -.reads.-> References
    Dataset -.trains.-> DualAR
```

**System Architecture Diagram**

The system consists of three main layers:

1. **User Interfaces:** Command-line tools (`tools/llama/generate.py`), Gradio WebUI (`tools/webui.py`), and REST API server (`tools/api_server.py`).
2. **Core Models:** The `DualARTransformer` architecture with asymmetric Slow AR (4B params) and Fast AR (400M params) paths. [README.md:118-124]()
3. **Supporting Components:** `FishTokenizer` for tiktoken-based processing and the VQGAN/DAC audio codec for waveform synthesis. [README.md:118-122]()

**Sources:** [README.md:113-124](), [docs/en/index.md:111-118]()

## Core Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `DualARTransformer` | `fish_speech/models/text2semantic/` | Main text-to-semantic model with dual autoregressive architecture. |
| `FishTokenizer` | `fish_speech/tokenizer.py` | Text tokenization using tiktoken-based encoding. |
| `VQGAN` / `DAC` | `fish_speech/models/vqgan/` | 10-codebook VQ-GAN encoder/decoder for audio synthesis. |
| `ModelManager` | `tools/api_server.py` | Model loading and lifecycle management for the API. |
| `TTSInferenceEngine` | `tools/api_server.py` | Orchestrates the inference pipeline from text to audio. |

**Sources:** [README.md:113-128](), [docs/zh/index.md:111-118]()

## Key Features

### Dual-Autoregressive Architecture

The generation process is split into two stages to optimize for both semantic coherence and acoustic fidelity.

```mermaid
graph LR
    Input["Text + Tags"] --> SlowAR["Slow AR<br/>Time Axis<br/>Semantic Tokens"]
    SlowAR --> FastAR["Fast AR<br/>Depth Axis<br/>Acoustic Tokens"]
    FastAR --> DAC_Dec["DAC Decoder<br/>Waveform"]
```

**Dual-AR Generation Pipeline**

- **Slow AR:** Operates along the time axis to predict the primary semantic codebook autoregressively. [README.md:120-121]()
- **Fast AR:** Generates the remaining 9 residual codebooks at each timestep for fine-grained acoustic details. [README.md:121-122]()

For details, see [System Architecture](#1.1).

**Sources:** [README.md:116-124](), [docs/en/index.md:111-118]()

### Fine-Grained Inline Control

Fish Audio S2 Pro supports unprecedented control over prosody and emotion via natural language tags embedded directly in text. [README.md:109-115]()

- **15,000+ Unique Tags:** Supports free-form text like `[whisper in small voice]` or `[professional broadcast tone]`. [README.md:112-114]()
- **Sub-word Level Control:** Instructions can be placed precisely at any position in the text. [README.md:78-80]()

**Sources:** [README.md:109-115](), [docs/zh/index.md:107-110]()

### Reinforcement Learning Alignment

The model utilizes **Group Relative Policy Optimization (GRPO)** for post-training alignment. [README.md:126-130]()

- **Reward Models:** Uses the same models that filtered the training data to ensure objective consistency. [README.md:127-128]()
- **Multi-dimensional Signals:** Rewards are based on semantic accuracy, instruction adherence, acoustic preference, and timbre similarity. [README.md:129-130]()

**Sources:** [README.md:126-130](), [docs/en/index.md:120-122]()

### Production Streaming via SGLang

Fish Audio S2 is structurally isomorphic to standard LLMs, allowing it to leverage **SGLang** for production-grade serving. [README.md:131-139]()

- **Optimizations:** Supports continuous batching, paged KV cache, and CUDA Graph Replay. [README.md:133-134]()
- **Performance:** Achieves a Real-Time Factor (RTF) of 0.195 and throughput of 3,000+ acoustic tokens/s on an H200 GPU. [README.md:136-138]()

**Sources:** [README.md:131-139](), [docs/zh/index.md:124-132]()

## Model Variants

| Model | Parameters | Availability | Description |
|-------|-----------|--------------|-------------|
| **S2-Pro** | 4B | [HuggingFace](https://huggingface.co/fishaudio/s2-pro) | Flagship model with maximum quality, stability, and multilingual support. |

**Sources:** [README.md:82-88](), [docs/zh/index.md:80-86]()

## Benchmark Performance

Fish Audio S2 achieves state-of-the-art results across several competitive benchmarks. [README.md:90-103]()

| Benchmark | Fish Audio S2 | Result Type |
|-----------|---------------|-------------|
| Seed-TTS Eval (CN) | **0.54%** | WER (Lower is better) |
| Seed-TTS Eval (EN) | **0.99%** | WER (Lower is better) |
| Audio Turing Test | **0.515** | Posterior Mean |
| EmergentTTS-Eval | **81.88%** | Win Rate |

**Sources:** [README.md:90-103](), [docs/en/index.md:88-101]()

## Repository Structure

```mermaid
graph TB
    Root["/"]
    
    FishSpeech["fish_speech/<br/>Core Logic"]
    Tools["tools/<br/>Scripts & Preprocessing"]
    Docs["docs/<br/>Multilingual Documentation"]
    
    FishSpeech --> Models["models/<br/>DualARTransformer, DAC"]
    FishSpeech --> Configs["configs/<br/>Training YAMLs"]
    
    Tools --> Preproc["vqgan/extract_vq.py<br/>llama/build_dataset.py"]
    Tools --> Serving["api_server.py<br/>webui.py"]
```

**Repository Directory Structure**

- **`fish_speech/`**: Core library containing model definitions and tokenizers. [fish_speech/models/text2semantic/]()
- **`tools/`**: Utilities for dataset preparation (`build_dataset.py`), feature extraction (`extract_vq.py`), and inference. [tools/llama/build_dataset.py](), [tools/vqgan/extract_vq.py]()
- **`checkpoints/`**: Directory for storing downloaded model weights (e.g., S2-Pro). [README.md:86-88]()

**Sources:** Inferred from file paths and repository organization.

## Technical Reports and Citations

The system is documented in the following technical reports:

1. **Fish-Speech v1.4** (2024): Foundational multilingual TTS approach. [README.md:174-182]()
2. **Fish Audio S2 Technical Report** (2026): Current architecture and GRPO alignment. [README.md:184-192]()

**Sources:** [README.md:172-193](), [docs/en/index.md:170-191]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md
- docs/en/index.md
- docs/zh/index.md
- fish_speech/models/dac/modded_dac.py
- fish_speech/models/text2semantic/inference.py
- fish_speech/models/text2semantic/lit_module.py
- fish_speech/models/text2semantic/llama.py
- fish_speech/train.py

</details>



This document details the Dual-Autoregressive (Dual-AR) architecture at the core of Fish Audio S2, explaining how the Slow AR and Fast AR paths work together with the RVQ audio codec to generate high-quality speech. The architecture combines a 4B parameter transformer for temporal modeling with a 400M parameter transformer for depth-wise codebook prediction.

## Dual-AR Architecture Overview

Fish Audio S2 uses a Dual-Autoregressive architecture that splits speech generation into two asymmetric stages: a **Slow AR** path that operates along the time axis to predict the primary semantic codebook, and a **Fast AR** path that generates the remaining 9 residual codebooks at each timestep.

**Diagram: Dual-AR Architecture and Code Entities**

```mermaid
graph TB
    subgraph Input["Input Processing"]
        TextTokens["Text Tokens"]
        VQCodes["Reference VQ Codes<br/>(num_codebooks, T)"]
        Embeddings["BaseTransformer.embeddings<br/>+<br/>BaseTransformer.codebook_embeddings"]
    end
    
    subgraph SlowAR["Slow AR Path (4B params)"]
        SlowLayers["BaseTransformer.layers<br/>(32 TransformerBlocks)"]
        SlowNorm["norm: RMSNorm"]
        SlowOutput["token_logits<br/>(vocab_size)"]
    end
    
    subgraph FastAR["Fast AR Path (400M params)"]
        FastProject["DualARTransformer.fast_project_in<br/>(dim → fast_dim)"]
        FastEmbed["DualARTransformer.fast_embeddings<br/>(codebook_size)"]
        FastLayers["DualARTransformer.fast_layers<br/>(4 TransformerBlocks)"]
        FastNorm["DualARTransformer.fast_norm: RMSNorm"]
        FastOutput["fast_output<br/>(codebook_size)"]
    end
    
    TextTokens --> Embeddings
    VQCodes --> Embeddings
    Embeddings --> SlowLayers
    SlowLayers --> SlowNorm
    SlowNorm --> SlowOutput
    SlowNorm --> FastProject
    
    FastProject --> FastEmbed
    FastEmbed --> FastLayers
    FastLayers --> FastNorm
    FastNorm --> FastOutput
    
    SlowOutput -->|"Codebook 0<br/>(semantic)"| Output["Output Codes<br/>(num_codebooks, T)"]
    FastOutput -->|"Codebooks 1-9<br/>(residual)"| Output
```

**Sources:** [README.md:113-120](), [fish_speech/models/text2semantic/llama.py:659-705](), [fish_speech/models/text2semantic/llama.py:723-795]()

## Model Configuration Classes

The architecture is configured through dataclass-based configuration objects that define model dimensions, layer counts, and architectural choices.

**Configuration Hierarchy:**

| Configuration Class | Purpose | Key Parameters |
|-------------------|---------|----------------|
| `BaseModelArgs` | Base configuration for all models | `vocab_size`, `n_layer`, `n_head`, `dim`, `max_seq_len` |
| `NaiveModelArgs` | Single-pass naive transformer | Inherits from `BaseModelArgs`, adds codebook output |
| `DualARModelArgs` | Dual-AR specific parameters | `n_fast_layer`, `fast_dim`, `fast_n_head`, `num_codebooks` |

**BaseModelArgs Key Parameters:**

```python
@dataclass
class BaseModelArgs:
    vocab_size: int = 32000          # Text vocabulary size
    n_layer: int = 32                # Number of transformer layers (Slow AR)
    n_head: int = 32                 # Number of attention heads
    dim: int = 4096                  # Model dimension (Slow AR)
    max_seq_len: int = 2048          # Maximum sequence length
    
    codebook_size: int = 160         # Size of each VQ codebook
    num_codebooks: int = 4           # Total number of codebooks (typically 10 for S2)
    semantic_begin_id: int           # Start of semantic token range
    semantic_end_id: int             # End of semantic token range
```

**DualARModelArgs Additional Parameters:**

```python
@dataclass
class DualARModelArgs(BaseModelArgs):
    n_fast_layer: int = 4            # Number of Fast AR transformer layers
    fast_dim: int | None = None      # Fast AR model dimension (defaults to dim)
    fast_n_head: int | None = None   # Fast AR attention heads
    fast_intermediate_size: int | None = None  # Fast AR FFN size
```

**Sources:** [fish_speech/models/text2semantic/llama.py:27-194]()

## BaseTransformer (Slow AR Path)

The `BaseTransformer` class implements the Slow AR path, a decoder-only transformer that processes text and VQ codes to generate the primary semantic codebook autoregressively along the time axis.

**Diagram: BaseTransformer Components**

```mermaid
graph TB
    subgraph Embeddings["Embedding Layer"]
        TextEmbed["BaseTransformer.embeddings<br/>(vocab_size, dim)"]
        CodeEmbed["BaseTransformer.codebook_embeddings<br/>(codebook_size × num_codebooks, dim)"]
    end
    
    subgraph TransformerStack["Transformer Stack"]
        Block1["TransformerBlock 0"]
        Block2["TransformerBlock 1"]
        BlockN["TransformerBlock n_layer-1"]
        
        Block1 --> Block2
        Block2 --> BlockN
    end
    
    subgraph Attention["TransformerBlock Components"]
        AttnNorm["attention_norm: RMSNorm"]
        Attn["attention: Attention<br/>wqkv, wo, kv_cache"]
        FFNNorm["ffn_norm: RMSNorm"]
        FFN["feed_forward: FeedForward<br/>w1, w2, w3"]
    end
    
    subgraph Output["Output Layers"]
        OutputNorm["norm: RMSNorm"]
        OutputLinear["output / embeddings.weight<br/>(tie_word_embeddings)"]
    end
    
    TextEmbed --> Block1
    CodeEmbed --> Block1
    BlockN --> OutputNorm
    OutputNorm --> OutputLinear
```

**Key Components:**

| Component | Class/Module | Purpose |
|-----------|--------------|---------|
| Token embeddings | `self.embeddings` | Converts text tokens to embeddings |
| Codebook embeddings | `self.codebook_embeddings` | Converts VQ codes to embeddings (summed across codebooks) |
| Transformer layers | `self.layers` (list of `TransformerBlock`) | `n_layer` stacked transformer blocks |
| Output normalization | `self.norm` (`RMSNorm`) | Final layer normalization |
| Output projection | `self.output` or tied embeddings | Projects to vocabulary logits |

**Embedding Strategy:**

The model combines text and VQ code embeddings through summation:

1. Text tokens are embedded via `embeddings(inp[:, 0])` [fish_speech/models/text2semantic/llama.py:326-327]()
2. VQ codes from all codebooks are embedded and summed: `sum(codebook_embeddings(inp[:, i+1] + i*codebook_size))` [fish_speech/models/text2semantic/llama.py:330-341]()
3. Only positions with semantic tokens receive VQ embeddings [fish_speech/models/text2semantic/llama.py:329-329]()
4. Final embedding: `text_embed + vq_embed_sum` [fish_speech/models/text2semantic/llama.py:345-345]()

**Sources:** [fish_speech/models/text2semantic/llama.py:249-467](), [fish_speech/models/text2semantic/llama.py:326-345]()

## DualARTransformer Architecture

The `DualARTransformer` extends `BaseTransformer` by adding a Fast AR path that operates perpendicular to the time axis. While the Slow AR path predicts one semantic token per timestep, the Fast AR path predicts all residual codebooks at that timestep in a single forward pass.

**Diagram: DualARTransformer Forward Pass**

```mermaid
graph TB
    subgraph SlowPath["Slow AR Forward (Time Axis)"]
        SlowInput["inp: (B, num_codebooks+1, T)"]
        SlowEmbed["embed()<br/>Text + VQ embeddings"]
        SlowTransform["BaseTransformer.forward()<br/>layers → norm"]
        SlowLogits["token_logits<br/>(B, T, vocab_size)"]
        SlowHidden["hidden_states<br/>(B, T, dim)"]
    end
    
    subgraph FastPath["Fast AR Forward (Depth Axis)"]
        FastProj["DualARTransformer.fast_project_in<br/>(dim → fast_dim)"]
        FastInput["Semantic positions only<br/>codebook_mask filter"]
        FastEmbed2["DualARTransformer.fast_embeddings<br/>(codebooks 1-9)"]
        FastConcat["Concatenate:<br/>[projected_hidden, codebook_embeds]"]
        FastTransform["fast_layers (4 blocks)<br/>fast_norm"]
        FastLogits["fast_output<br/>(B, num_codebooks, codebook_size)"]
    end
    
    SlowInput --> SlowEmbed
    SlowEmbed --> SlowTransform
    SlowTransform --> SlowLogits
    SlowTransform --> SlowHidden
    
    SlowHidden --> FastProj
    FastProj --> FastInput
    FastInput --> FastConcat
    FastEmbed2 --> FastConcat
    FastConcat --> FastTransform
    FastTransform --> FastLogits
    
    SlowLogits --> Output["TransformerForwardResult"]
    FastLogits --> Output
```

**Fast AR Implementation Details:**

The Fast AR path processes only positions where semantic tokens are generated:

1. **Filtering:** Extract hidden states where `labels[:, 0]` is in semantic token range [fish_speech/models/text2semantic/llama.py:724-729]()
2. **Projection:** Project from Slow AR dimension to Fast AR dimension if `fast_dim != dim` [fish_speech/models/text2semantic/llama.py:734-734]()
3. **Embedding:** Embed codebooks 1 through (num_codebooks-1) using `fast_embeddings` [fish_speech/models/text2semantic/llama.py:738-744]()
4. **Concatenation:** Concatenate projected hidden state with codebook embeddings along sequence dimension [fish_speech/models/text2semantic/llama.py:750-750]()
5. **Processing:** Pass through `n_fast_layer` transformer blocks with Fast AR dimensions [fish_speech/models/text2semantic/llama.py:756-758]()
6. **Output:** Generate logits for all residual codebooks simultaneously [fish_speech/models/text2semantic/llama.py:760-760]()

**Sources:** [fish_speech/models/text2semantic/llama.py:659-796](), [fish_speech/models/text2semantic/llama.py:723-795]()

## RVQ Audio Codec Structure

The model uses a Residual Vector Quantization (RVQ) codec with 10 codebooks operating at approximately 21 Hz frame rate. This structure enables hierarchical audio representation with varying levels of detail.

**Diagram: RVQ Codebook Organization**

```mermaid
graph TB
    subgraph Codebooks["10-Level RVQ Hierarchy"]
        CB0["Codebook 0: Semantic<br/>(Slow AR prediction)<br/>Primary audio features"]
        CB1["Codebook 1: Residual<br/>(Fast AR prediction)<br/>Refinement layer 1"]
        CB2["Codebook 2: Residual<br/>(Fast AR prediction)<br/>Refinement layer 2"]
        CB9["Codebook 9: Residual<br/>(Fast AR prediction)<br/>Finest detail layer"]
        
        CB0 --> CB1
        CB1 --> CB2
        CB2 --> CB9
    end
    
    subgraph Generation["Generation Strategy"]
        SlowGen["Slow AR generates CB0<br/>autoregressively<br/>(4B params along time)"]
        FastGen["Fast AR generates CB1-9<br/>in parallel per timestep<br/>(400M params along depth)"]
    end
    
    SlowGen --> CB0
    FastGen --> CB1
    FastGen --> CB2
    FastGen --> CB9
```

**Codebook Configuration:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `num_codebooks` | 10 | Total codebook layers [README.md:113-116]() |
| `codebook_size` | 160 (configurable) | Vocabulary size per codebook [fish_speech/models/text2semantic/llama.py:48]() |
| Frame rate | ~21 Hz | Temporal resolution [README.md:113-116]() |
| Slow AR coverage | Codebook 0 only | Semantic information [README.md:115-116]() |
| Fast AR coverage | Codebooks 1-9 | Acoustic refinement [README.md:116-116]() |

**Sources:** [README.md:115-120](), [fish_speech/models/text2semantic/llama.py:48-49](), [fish_speech/models/dac/modded_dac.py:1-100]()

## Inference Generation Flow

During inference, the Dual-AR architecture generates tokens through an iterative process that alternates between Slow AR and Fast AR predictions.

**Diagram: Token Generation Loop**

```mermaid
graph TB
    subgraph Initialization["Initialization"]
        SetupCache["setup_caches()<br/>KVCache for each layer"]
        PrepareInput["Prepare prompt:<br/>text tokens + reference VQ codes"]
        InitPos["input_pos = 0..T"]
    end
    
    subgraph PrefillPhase["Prefill Phase"]
        PrefillSlow["Slow AR: forward_generate()<br/>Process entire prompt<br/>Update KV cache"]
        PrefillFast["Fast AR: forward_generate_fast()<br/>Generate first codebook set"]
    end
    
    subgraph GenerationLoop["Generation Loop (decode_n_tokens)"]
        LoopStart["For i in range(max_new_tokens)"]
        
        subgraph SlowStep["Slow AR Step"]
            SlowForward["forward_generate(cur_token, input_pos)<br/>Returns: token_logits, hidden_states"]
            SlowSample["Sample main token:<br/>logits_to_probs() + multinomial"]
            SlowRAS["RAS check:<br/>Use high-temp sample if repetition"]
        end
        
        subgraph FastStep["Fast AR Step"]
            FastInit["input_pos_fast = 0<br/>forward_generate_fast(hidden, 0)"]
            FastLoop["For codebook_idx in 1..9:<br/>forward_generate_fast(hidden, codebook_idx)"]
            FastSample["Sample each codebook:<br/>logits_to_probs() + multinomial"]
        end
        
        UpdatePos["input_pos += 1"]
        CheckEnd["Check if main_token == im_end_id"]
    end
    
    SetupCache --> PrepareInput
    PrepareInput --> InitPos
    InitPos --> PrefillSlow
    PrefillSlow --> PrefillFast
    
    PrefillFast --> LoopStart
    LoopStart --> SlowForward
    SlowForward --> SlowSample
    SlowSample --> SlowRAS
    SlowRAS --> FastInit
    FastInit --> FastLoop
    FastLoop --> FastSample
    FastSample --> UpdatePos
    UpdatePos --> CheckEnd
    CheckEnd -->|"Not end"| LoopStart
    CheckEnd -->|"im_end_id"| OutputTokens["Return generated tokens"]
```

**Key Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `generate()` | [fish_speech/models/text2semantic/inference.py:243-359]() | Main generation orchestration |
| `decode_one_token_ar()` | [fish_speech/models/text2semantic/inference.py:96-181]() | Single timestep generation with Dual-AR |
| `decode_n_tokens()` | [fish_speech/models/text2semantic/inference.py:184-238]() | Loop for generating N tokens |
| `forward_generate()` | [fish_speech/models/text2semantic/llama.py:390-466]() | Slow AR forward pass with KV cache |
| `forward_generate_fast()` | [fish_speech/models/text2semantic/llama.py:798-816]() | Fast AR forward pass for codebooks |

**Generation Strategy:**

1. **Prefill:** Process prompt tokens through Slow AR, cache KV states [fish_speech/models/text2semantic/inference.py:295-305]()
2. **Slow AR:** Generate main token using cached KV states and constrained decoding [fish_speech/models/text2semantic/inference.py:116-121]()
3. **Repetition Aware Sampling (RAS):** Check last tokens; use high-temperature sample if repeating [fish_speech/models/text2semantic/inference.py:123-146]()
4. **Fast AR:** Using the Slow AR hidden state, generate all residual codebooks sequentially [fish_speech/models/text2semantic/inference.py:155-177]()
5. **Iteration:** Repeat until `im_end_id` or max length [fish_speech/models/text2semantic/inference.py:218-228]()

**Sources:** [fish_speech/models/text2semantic/inference.py:96-359](), [fish_speech/models/text2semantic/llama.py:390-466](), [fish_speech/models/text2semantic/llama.py:798-816]()

## KV Cache Mechanism

The KV cache mechanism enables efficient autoregressive generation by caching key and value tensors from the attention mechanism, avoiding recomputation of previous timesteps.

**Diagram: KV Cache Structure**

```mermaid
graph TB
    subgraph CacheClass["KVCache Class"]
        KBuffer["k_cache: Tensor<br/>(max_batch_size, n_heads, max_seq_len, head_dim)"]
        VBuffer["v_cache: Tensor<br/>(max_batch_size, n_heads, max_seq_len, head_dim)"]
        UpdateMethod["update(input_pos, k_val, v_val)<br/>In-place cache update"]
    end
    
    subgraph SetupPhase["Cache Setup"]
        ModelSetup["model.setup_caches(max_batch_size, max_seq_len, dtype)"]
        LayerSetup["For each TransformerBlock:<br/>block.attention.kv_cache = KVCache(...)"]
        SlowCache["Slow AR layers: max_seq_len cache"]
        FastCache["Fast AR layers: num_codebooks cache"]
    end
    
    subgraph UsagePhase["Cache Usage During Generation"]
        Prefill["Prefill: Update cache positions 0..T<br/>(prompt length T)"]
        Generate["Generation: Update cache position T+i<br/>(i-th new token)"]
        Retrieve["Attention: Retrieve k_cache[:,:,:max_pos+1], v_cache[:,:,:max_pos+1]"]
    end
    
    ModelSetup --> LayerSetup
    LayerSetup --> SlowCache
    LayerSetup --> FastCache
    
    SlowCache --> Prefill
    FastCache --> Prefill
    Prefill --> Generate
    Generate --> Retrieve
    
    KBuffer --> UpdateMethod
    VBuffer --> UpdateMethod
```

**Cache Configuration:**

| Model Path | Cache Dimensions | Purpose |
|------------|-----------------|---------|
| Slow AR layers | `(batch, n_heads, max_seq_len, head_dim)` | Cache for temporal generation [fish_speech/models/text2semantic/llama.py:201]() |
| Fast AR layers | `(batch, n_heads, num_codebooks, head_dim)` | Cache for codebook generation [fish_speech/models/text2semantic/llama.py:712]() |

**Cache Lifecycle:**

1. **Setup:** Call `model.setup_caches()` before generation, creating buffers [fish_speech/models/text2semantic/llama.py:307-324]()
2. **Prefill:** Process entire prompt, updating cache at positions 0..T-1 [fish_speech/models/text2semantic/inference.py:295-305]()
3. **Generation:** Update cache position T+i for each new token [fish_speech/models/text2semantic/llama.py:206-214]()
4. **Cleanup:** Cache persists across calls if `model._cache_setup_done` is True [fish_speech/models/text2semantic/inference.py:281-289]()

**Sources:** [fish_speech/models/text2semantic/llama.py:196-214](), [fish_speech/models/text2semantic/llama.py:307-324](), [fish_speech/models/text2semantic/llama.py:707-721](), [fish_speech/models/text2semantic/inference.py:281-289]()

## GRPO Alignment and Reward Models

Fish Audio S2 uses Group Relative Policy Optimization (GRPO) for post-training alignment. This reinforcement learning strategy ensures the model follows paralinguistic instructions and maintains semantic accuracy.

**Alignment Strategy:**

1. **Reward Models:** The same models used for data filtering and annotation are reused as reward models [README.md:121-123]().
2. **Reward Signals:**
   - **Semantic Accuracy:** Ensuring generated speech matches the input text.
   - **Instruction Adherence:** Following tags like `[whisper]` or `[excited]`.
   - **Acoustic Preference:** Scoring for audio quality and naturalness.
   - **Timbre Similarity:** Matching the reference audio characteristics.
3. **Training Process:** Handled via `TextToSemantic` lit module and standard Lightning trainers [fish_speech/models/text2semantic/lit_module.py:16-25](), [fish_speech/train.py:36-129]().

**Sources:** [README.md:120-123](), [fish_speech/models/text2semantic/lit_module.py:16-211](), [fish_speech/train.py:36-129]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- compose.base.yml
- compose.yml
- docker/Dockerfile
- docs/en/install.md
- docs/zh/install.md
- inference.ipynb
- pyproject.toml
- uv.lock

</details>



This document covers the installation process, dependency management, and initial configuration required to run the Fish Audio S2 text-to-speech system. It includes Conda, UV package manager, and Docker-based installation methods, along with hardware backend configuration for CUDA, CPU, Intel Arc XPU, and AMD ROCm.

For detailed configuration of the development environment, see [Environment Setup](#2.1). For production-specific containerization, see [Docker Deployment](#2.2).

## System Requirements

Fish Audio S2 has specific hardware and software requirements that vary depending on the chosen deployment method.

### Hardware Requirements

| Component | Minimum Specification | Recommended | Purpose |
|-----------|----------------------|-------------|---------|
| GPU Memory (CUDA) | 24GB VRAM | H200/A100 | Inference with 4B parameter model |
| GPU (Intel Arc XPU) | Intel Arc GPU | - | Experimental XPU backend support |
| GPU (AMD ROCm) | RDNA3 / RDNA4 | Radeon PRO W7900 | AMD hardware support |
| CPU | Multi-core processor | - | CPU-only fallback mode |
| System | Linux, WSL | Ubuntu 24.04 | Primary supported platforms |

**Note**: The `compile` option (utilizing `torch.compile`) is not supported on Windows and macOS. Linux is required for this optimization. [docs/en/install.md:64-66]()

### System Dependencies

The following system packages are required for audio processing and build tools:

| Component | Purpose | Package Names |
|-----------|---------|---------------|
| Audio Libraries | Sox audio processing | `libsox-dev` |
| Port Audio | Audio I/O and `pyaudio` | `portaudio19-dev`, `libportaudio2` |
| Media Processing | FFmpeg for audio/video | `ffmpeg` |
| Build Tools | Compiling dependencies | `build-essential`, `cmake` |

**Install on Ubuntu/Debian:**
```bash
apt install portaudio19-dev libsox-dev ffmpeg build-essential cmake
```

Sources: [docs/en/install.md:10-13](), [pyproject.toml:15-50](), [docker/Dockerfile:148-156]()

### Python Requirements

- **Python Version**: >=3.10 (3.12 recommended) [pyproject.toml:9]()
- **Core Frameworks**: PyTorch 2.8.0, Torchaudio 2.8.0 [pyproject.toml:17-18]()
- **Package Manager**: UV (recommended for speed) or Conda [pyproject.toml:74-87]()

## Installation Methods

Fish Audio S2 supports three primary installation methods: Conda, UV, and Docker.

### Method 1: Conda Installation

Conda is recommended for local development where environment isolation is required.

```bash
conda create -n fish-speech python=3.12
conda activate fish-speech

# GPU installation (choose CUDA version: cu126, cu128, cu129)
pip install -e .[cu129]

# CPU-only installation
pip install -e .[cpu]
```

Sources: [docs/en/install.md:15-33]()

### Method 2: UV Installation

UV provides the fastest dependency resolution and uses the `uv.lock` file for reproducible builds.

```bash
# GPU installation
uv sync --python 3.12 --extra cu129

# CPU-only installation
uv sync --python 3.12 --extra cpu
```

Sources: [docs/en/install.md:35-45](), [uv.lock:1-10]()

### Method 3: Intel Arc XPU & AMD ROCm

Fish Audio S2 provides support for non-NVIDIA accelerators.

- **Intel Arc**: Requires `libstdcxx` and nightly XPU builds of PyTorch. [docs/en/install.md:47-63]()
- **AMD ROCm**: Supported via specialized Docker images (`docker/Dockerfile.rocm`) for RDNA3/RDNA4 architectures. [docs/en/install.md:193-212]()

### Installation Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        Conda["Conda Setup"]
        UV["UV Sync"]
        Docker["Docker Build/Compose"]
    end
    
    subgraph "Backend Config [pyproject.toml]"
        CU129["extra: cu129"]
        CPU["extra: cpu"]
        ROCm["ROCm (via Docker)"]
        XPU["XPU (Manual pip)"]
    end
    
    subgraph "Core Dependencies"
        Torch["torch==2.8.0"]
        DAC["descript-audio-codec"]
        Transformers["transformers<=4.57.3"]
        Lightning["lightning>=2.1.0"]
    end
    
    subgraph "Code Entities"
        Model["fish_speech.models"]
        Tools["tools/run_webui.py"]
    end
    
    Conda --> CU129
    UV --> CU129
    Docker --> ROCm
    
    CU129 --> Torch
    CPU --> Torch
    
    Torch --> Model
    DAC --> Model
    Transformers --> Model
    Model --> Tools
```

Sources: [pyproject.toml:15-50](), [docs/en/install.md:1-66](), [docker/Dockerfile:1-38]()

## Docker Installation

Docker provides a containerized environment with all dependencies pre-configured.

For details, see [Docker Deployment](#2.2).

### Docker Compose Profiles

Fish Speech uses Docker profiles to separate the WebUI and API server services.

```bash
# Start WebUI (CUDA default)
docker compose --profile webui up

# Start API Server
docker compose --profile server up
```

Sources: [compose.yml:4-27](), [docs/en/install.md:80-103]()

### Volume Mounts and Persistence

The following directories must be mounted for the container to function:

| Local Path | Container Path | Purpose |
|-----------|----------------|---------|
| `./checkpoints` | `/app/checkpoints` | Stores model weights (e.g., `openaudio-s1-mini`) |
| `./references` | `/app/references` | Stores reference audio for cloning |

Sources: [compose.base.yml:11-13](), [.dockerignore:87-97](), [docs/en/install.md:172-178]()

## Environment Configuration

### Runtime Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `COMPILE` | `0` | Enable `torch.compile` for ~10x speedup [docs/en/install.md:179-180]() |
| `BACKEND` | `cuda` | Set to `cpu` for non-GPU systems [compose.base.yml:7]() |
| `CUDA_VER` | `12.9.0` | Base image CUDA version [docker/Dockerfile:64]() |
| `UV_EXTRA` | `cu129` | PyTorch CUDA variant [docker/Dockerfile:66]() |

## Installation Verification

Verify your installation by running a complete inference pipeline.

### Inference Workflow Diagram

```mermaid
sequenceDiagram
    participant User
    participant DAC as "models/dac/inference.py"
    participant T2S as "models/text2semantic/inference.py"
    participant Weights as "checkpoints/"

    User->>DAC: Encode Ref Audio (-i ref.wav)
    DAC->>Weights: Load codec.pth
    DAC-->>User: Save fake.npy (VQ Tokens)
    
    User->>T2S: Generate Semantic Tokens (--text "...")
    T2S->>Weights: Load llama checkpoint
    T2S->>User: Save codes_0.npy
    
    User->>DAC: Decode Semantic Tokens (-i codes_0.npy)
    DAC-->>User: Save final fake.wav
```

Sources: [inference.ipynb:103-191](), [fish_speech/models/text2semantic/inference.py:209-222]()

### Verification Commands
1. **Encode**: `python fish_speech/models/dac/inference.py -i ref.wav --checkpoint-path checkpoints/codec.pth` [inference.ipynb:123-125]()
2. **Semantic**: `python fish_speech/models/text2semantic/inference.py --text "text" --prompt-tokens fake.npy --checkpoint-path checkpoints/model` [inference.ipynb:157-162]()
3. **Decode**: `python fish_speech/models/dac/inference.py -i codes_0.npy --checkpoint-path checkpoints/codec.pth` [inference.ipynb:183-186]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/en/install.md
- docs/ja/install.md
- docs/ko/install.md
- docs/pt/install.md
- docs/zh/install.md
- inference.ipynb
- pyproject.toml
- uv.lock

</details>



This document details the environment configuration, dependency management, and installation paths for the Fish Audio S2 system. It covers Conda, UV, and pip-based workflows, hardware prerequisites, and verification steps.

## System Requirements

Fish Audio S2 is designed for high-performance speech synthesis and requires specific hardware backends for optimal execution.

### Hardware Prerequisites

| Component | Minimum Specification | Recommended | Purpose |
|-----------|----------------------|-------------|---------|
| **GPU Memory** | 24GB VRAM | 40GB+ (A100/H200) | Inference with 4B parameter models [docs/en/install.md:3]() |
| **GPU Backend** | NVIDIA CUDA (12.6+) | CUDA 12.9 | Primary high-speed inference [pyproject.toml:61-72]() |
| **Alternative GPU** | Intel Arc (XPU) | Intel Arc Series | Experimental XPU support [docs/en/install.md:46-48]() |
| **Alternative GPU** | AMD ROCm | RDNA3 / RDNA4 | Native ROCm support via Docker [docs/en/install.md:193-199]() |
| **OS** | Linux, WSL | Ubuntu 24.04 | `torch.compile` support [docs/en/install.md:4]() |

### Software Dependencies

The system relies on several low-level audio and build libraries:

- **Audio Processing**: `portaudio19-dev`, `libsox-dev` [docs/en/install.md:12]()
- **Media Handling**: `ffmpeg` [docs/en/install.md:12]()
- **Python**: Version **>= 3.10** (3.12 recommended) [pyproject.toml:9]()

Sources: [docs/en/install.md:1-13](), [pyproject.toml:1-15](), [docs/en/install.md:193-202]()

---

## Installation Paths

Fish Audio S2 supports three main installation paths. Each path manages the core dependencies defined in `pyproject.toml`.

### Core Dependency Specification

The following primary packages are required for the system to function:
- **Tensors/Audio**: `torch==2.8.0`, `torchaudio==2.8.0` [pyproject.toml:17-18]()
- **Modeling**: `transformers<=4.57.3`, `lightning>=2.1.0` [pyproject.toml:19-21]()
- **Tokenization**: `tiktoken>=0.8.0` [pyproject.toml:45]()
- **Codec**: `descript-audio-codec` [pyproject.toml:48]()

### 1. Conda Path (Recommended for Development)

Conda allows for isolated environments and easy management of non-Python dependencies like `pyaudio`.

```bash
conda create -n fish-speech python=3.12
conda activate fish-speech

# Install with specific CUDA version (cu126, cu128, or cu129)
pip install -e .[cu129]

# CPU-only fallback
pip install -e .[cpu]
```

*Note: If `pyaudio` fails during pip installation, install it via conda first: `conda install pyaudio`.* [docs/en/install.md:30-33]()

### 2. UV Path (Fastest Setup)

The `uv` package manager is used for rapid dependency resolution. It uses the `uv.lock` file for reproducible builds. `uv` handles complex dependency overrides, such as forcing `protobuf>=3.20.0` to resolve conflicts with `descript-audiotools` [pyproject.toml:74-79]().

```bash
# GPU installation with CUDA 12.9
uv sync --python 3.12 --extra cu129

# CPU-only installation
uv sync --python 3.12 --extra cpu
```

Sources: [docs/en/install.md:35-45](), [uv.lock:1-5](), [pyproject.toml:74-87]()

### 3. Intel Arc (XPU) Path

For Intel hardware, a specific installation flow using the nightly XPU indices is required.

```bash
conda create -n fish-speech python=3.12
conda activate fish-speech
conda install libstdcxx -c conda-forge

# Install Intel-specific PyTorch
pip install --pre torch torchvision torchaudio --index-url https://download.pytorch.org/whl/nightly/xpu
pip install -e .
```

Sources: [docs/en/install.md:46-63]()

---

## Environment Implementation and Data Flow

The environment setup bridges the gap between system-level libraries and the Python execution space.

### Dependency and Build Architecture

This diagram illustrates how system-level drivers and libraries are mapped to the code entities that consume them.

```mermaid
graph TD
    subgraph "System_Space"
        OS["Linux / WSL"]
        DRV["NVIDIA/Intel/AMD Drivers"]
        LIBS["portaudio / sox / ffmpeg"]
    end

    subgraph "Environment_Manager"
        PY["Python 3.12"]
        UV["uv.lock / pyproject.toml"]
        VENV[".venv / fishenv"]
    end

    subgraph "Code_Entity_Space"
        TORCH["torch.nn (DualARTransformer / NaiveTransformer)"]
        LIGHTNING["Lightning (Trainer / LightningModule)"]
        GRADIO["Gradio (run_webui.py)"]
    end

    OS --> DRV
    DRV --> PY
    LIBS --> TORCH
    UV --> VENV
    VENV --> TORCH
    VENV --> LIGHTNING
    VENV --> GRADIO
```

Sources: [pyproject.toml:1-50](), [docs/en/install.md:1-13](), [docs/en/install.md:193-202]()

### Inference Stack Initialization

When the environment is correctly set up, the inference scripts initialize the hardware backends and optimization layers.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Text["User Text Input"]
        Ref["Reference Audio"]
    end

    subgraph "Code_Entity_Space"
        direction TB
        INF_T2S["fish_speech.models.text2semantic.inference"]
        INF_DAC["fish_speech.models.dac.inference"]
        COMP["torch.compile (torch._inductor.config)"]
        VAD["silero-vad"]
    end

    Text --> INF_T2S
    Ref --> INF_DAC
    INF_T2S --> COMP
    INF_DAC --> VAD
    COMP --> Output["Generated Speech"]
```

Sources: [inference.ipynb:123-125](), [inference.ipynb:157-162](), [pyproject.toml:43]()

---

## Verification of Installation

To ensure the environment is correctly configured, perform the following verification steps.

### 1. Hardware and Optimization Check
Verify that `torch.compile` is available. Note that this is not supported on Windows/macOS [docs/en/install.md:64-66]().

```python
import torch
print(f"CUDA Available: {torch.cuda.is_available()}")
# Test if inductor is configurable
import torch._inductor.config
torch._inductor.config.coordinate_descent_tuning = True
```

### 2. Functional Inference Test
Run a breakdown inference to verify both the `DualARTransformer` (Text-to-Semantic) and `DAC` (Codec) components.

**Step A: Encode Reference**
```bash
python fish_speech/models/dac/inference.py \
    -i "reference.wav" \
    --checkpoint-path "checkpoints/openaudio-s1-mini/codec.pth"
```
*Expected: Produces `fake.npy` (semantic tokens).* [inference.ipynb:123-125]()

**Step B: Generate Tokens**
```bash
python fish_speech/models/text2semantic/inference.py \
    --text "Hello world" \
    --prompt-tokens "fake.npy" \
    --checkpoint-path "checkpoints/openaudio-s1-mini"
```
*Expected: Produces `codes_0.npy`.* [inference.ipynb:157-162]()

**Step C: Decode to Audio**
```bash
python fish_speech/models/dac/inference.py \
    -i "codes_0.npy" \
    --checkpoint-path "checkpoints/openaudio-s1-mini/codec.pth"
```
*Expected: Produces `fake.wav`.* [inference.ipynb:183-186]()

---

## Performance Tuning

For production-grade setups, the following environment variables should be configured:

| Variable | Recommended Value | Purpose |
|----------|-------------------|---------|
| `COMPILE` | `1` | Enable ~10x speedup via `torch.compile` [docs/en/install.md:179]() |
| `HF_ENDPOINT` | `https://hf-mirror.com` | Accelerated downloads for specific regions [inference.ipynb:61]() |
| `ROCBLAS_USE_HIPBLASLT` | `0` | Stability for AMD RDNA4 (gfx1201) [docs/en/install.md:221]() |

Sources: [docs/en/install.md:179-181](), [inference.ipynb:60-64](), [docs/en/install.md:221-228]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .github/workflows/build-docker-image.yml
- compose.base.yml
- compose.rocm.yml
- compose.yml
- docker/Dockerfile
- docker/Dockerfile.rocm
- dockerfile.dev
- entrypoint.sh

</details>



This document provides a technical overview of the containerization and deployment strategies for Fish Speech. The system utilizes a multi-stage Docker build process to support diverse environments, including CUDA-accelerated, AMD ROCm, and CPU-only targets, while maintaining a secure, non-root execution environment.

## Container Architecture

Fish Speech employs a sophisticated multi-stage `Dockerfile` designed for efficiency and small image sizes. It separates system dependencies, the `uv` package manager, and final application targets.

### Multi-Stage Build Pipeline

The build process is branched based on the `BACKEND` argument to optimize for either NVIDIA GPUs or general-purpose CPUs.

```mermaid
graph TD
    subgraph "Base Layer Selection"
        base_cuda["base-cuda (nvidia/cuda:runtime)"]
        base_cpu["base-cpu (python:slim)"]
    end

    subgraph "Dependency Management"
        uv_bin["uv-bin (ghcr.io/astral-sh/uv)"]
        app_base["app-base (System Deps: ffmpeg, libsox, etc.)"]
    end

    subgraph "Application Targets"
        webui_target["webui target (tools/run_webui.py)"]
        server_target["server target (tools/api_server.py)"]
    end

    base_cuda --> app_base
    base_cpu --> app_base
    uv_bin --> app_base
    
    app_base -- "uv sync" --> webui_target
    app_base -- "uv sync" --> server_target

    style webui_target stroke-width:2px
    style server_target stroke-width:2px
```

**Sources:** [docker/Dockerfile:83-132](), [docker/Dockerfile:278-374]()

### Build Arguments and Configuration

The following arguments control the build behavior:

| Argument | Default | Description |
| :--- | :--- | :--- |
| `BACKEND` | `cuda` | Hardware target: `cuda` or `cpu`. [docker/Dockerfile:67]() |
| `CUDA_VER` | `12.9.0` | Base NVIDIA CUDA version. [docker/Dockerfile:64]() |
| `UV_EXTRA` | `cu129` | `uv` extra group (e.g., `cu126`, `cpu`). [docker/Dockerfile:66]() |
| `PY_VER` | `3.12` | Python runtime version. [docker/Dockerfile:70]() |
| `UV_VERSION` | `0.8.15` | Version of the `uv` package manager. [docker/Dockerfile:71]() |

## Available Targets and Entrypoints

The system defines specific targets within the `Dockerfile` to separate the WebUI from the production API server.

### WebUI Target
- **Purpose:** Interactive speech generation via Gradio.
- **Entrypoint:** Executes `uv run tools/run_webui.py`. [docker/Dockerfile:316-320]()
- **Port:** Default `7860`. [docker/Dockerfile:321]()
- **Health Check:** Monitors `http://localhost:7860/health`. [docker/Dockerfile:322-323]()

### Server Target
- **Purpose:** High-performance REST API for TTS integration.
- **Entrypoint:** Executes `uv run tools/api_server.py`. [docker/Dockerfile:365-369]()
- **Port:** Default `8080`. [docker/Dockerfile:370]()
- **Health Check:** Monitors `http://localhost:8080/v1/health`. [docker/Dockerfile:371-372]()

### Development Target
- **Purpose:** Interactive development and debugging.
- **Tools:** Includes `git`, `cmake`, `protobuf-compiler`, and `aria2`. [dockerfile.dev:6-24]()
- **Shell:** Configured with `zsh` and `oh-my-zsh`. [dockerfile.dev:33-37]()

## AMD ROCm Support

For AMD hardware (RDNA3 / RDNA4), a dedicated `docker/Dockerfile.rocm` is provided. This variant utilizes the `rocm/pytorch` base image to provide a gfx-tuned PyTorch environment without pulling CUDA dependencies.

### ROCm Implementation Details
- **Base Image:** `rocm/pytorch:rocm7.2.3_ubuntu24.04_py3.12_pytorch_release_2.9.1`. [docker/Dockerfile.rocm:18]()
- **Optimization:** `ROCBLAS_USE_HIPBLASLT=0` is set to ensure compatibility with RDNA architectures. [docker/Dockerfile.rocm:25]()
- **Dependency Handling:** Uses `pip install --no-deps` for the local package to prevent overwriting the ROCm-optimized PyTorch build. [docker/Dockerfile.rocm:50]()
- **Entrypoints:** Uses shell scripts (`start_webui.sh`, `start_server.sh`) to inject model paths and `--compile` flags. [docker/Dockerfile.rocm:71-80](), [docker/Dockerfile.rocm:94-104]()

**Sources:** [docker/Dockerfile.rocm:1-107](), [compose.rocm.yml:1-59]()

## Docker Compose Setup

The project uses a modular Compose setup. `compose.base.yml` defines the core service logic, which is then extended by `compose.yml` for standard backends and `compose.rocm.yml` for AMD hardware.

### Service Profiles and Resource Mapping

The system uses Docker Compose profiles to launch either the `webui` or `server`.

| Service | Profile | Port | Description |
| :--- | :--- | :--- | :--- |
| `webui` | `webui` | `7860` | Extends `app-base` for UI. [compose.yml:4-14]() |
| `server` | `server` | `8080` | Extends `app-base` for API. [compose.yml:16-26]() |

### Volume Mounts and Data Flow

Crucially, Docker images **do not** contain model checkpoints. These must be mounted from the host.

```mermaid
flowchart LR
    subgraph "Host Filesystem"
        ckpt_dir["./checkpoints/"]
        ref_dir["./references/"]
    end

    subgraph "Docker Container"
        app_ckpt["/app/checkpoints"]
        app_ref["/app/references"]
        app_logic_web["tools/run_webui.py"]
        app_logic_api["tools/api_server.py"]
    end

    ckpt_dir -- "Read-Write Mount" --> app_ckpt
    ref_dir -- "Read-Write Mount" --> app_ref
    app_ckpt --> app_logic_web
    app_ckpt --> app_logic_api
    app_ref --> app_logic_web
    app_ref --> app_logic_api
```

**Sources:** [compose.base.yml:11-13](), [docker/Dockerfile:3-4](), [docker/Dockerfile:196-198]()

## CI/CD Pipeline

Automated builds are handled via GitHub Actions, pushing images to Docker Hub for every main branch update and version tag.

### Build Matrix and Platforms
The pipeline builds four primary image combinations using a strategy matrix:
1. `target: webui` + `backend: cuda` (Platform: `linux/amd64`)
2. `target: webui` + `backend: cpu` (Platforms: `linux/amd64, linux/arm64`)
3. `target: server` + `backend: cuda` (Platform: `linux/amd64`)
4. `target: server` + `backend: cpu` (Platforms: `linux/amd64, linux/arm64`)

**Sources:** [.github/workflows/build-docker-image.yml:13-16](), [.github/workflows/build-docker-image.yml:39-46]()

### Image Tagging Strategy
- **Nightly:** `fishaudio/fish-speech:target-backend-nightly`
- **Versioned:** `fishaudio/fish-speech:target-backend-vX.X.X`
- **Latest:** The `webui-cuda` build is aliased as `latest`.

**Sources:** [.github/workflows/build-docker-image.yml:59-63]()

## Security and Optimization

### Non-Root Execution
The `Dockerfile` creates a user `fish` (UID 1000) to avoid running processes as root. All application files in `/app` and cache directories are owned by this user.
**Sources:** [docker/Dockerfile:178-193](), [docker/Dockerfile:207]()

### Model Compilation
The `COMPILE` environment variable (default `0` for CUDA/CPU, `1` for ROCm) determines if `torch.compile` is invoked during runtime. Enabling this significantly increases initial startup time but improves inference throughput.
**Sources:** [compose.base.yml:15](), [docker/Dockerfile.rocm:59](), [docker/Dockerfile:250-255]()

### GPU Access
For CUDA builds, the `compose.base.yml` includes the `nvidia` driver reservation. For ROCm, `compose.rocm.yml` maps `/dev/kfd` and `/dev/dri` devices.
**Sources:** [compose.base.yml:17-23](), [compose.rocm.yml:25-27]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- API_FLAGS.txt
- fish_speech/content_sequence.py
- fish_speech/conversation.py
- fish_speech/models/dac/inference.py
- fish_speech/models/dac/modded_dac.py
- fish_speech/models/text2semantic/inference.py
- fish_speech/models/text2semantic/lit_module.py
- fish_speech/models/text2semantic/llama.py
- fish_speech/tokenizer.py
- fish_speech/train.py

</details>



## Purpose and Scope

This page provides an overview of the major model components that comprise the Fish Audio S2 text-to-speech system: Text-to-Semantic models, Audio Codec, and Text Processing. Each component is introduced at a high level, with implementation details covered in the following subsections:

- For detailed architecture of transformer models, including the `DualARTransformer` and LoRA support, see [Text-to-Semantic Models](#3.1).
- For audio encoding/decoding specifics using the modified DAC architecture, see [Audio Codec (DAC/VQGAN)](#3.2).
- For tokenization and multimodal message structures, see [Text Processing and Tokenization](#3.3).

## System Component Overview

Fish Audio S2 consists of three primary components that work together to transform text into speech:

| Component | Primary Classes | Responsibility |
|-----------|----------------|----------------|
| **Text-to-Semantic** | `NaiveTransformer`, `DualARTransformer` | Convert text tokens to semantic codebook indices using autoregressive generation. |
| **Audio Codec** | `CodecMixin`, `Snake1d`, `VQResult` | Encode audio to discrete codes and reconstruct waveforms using a modified DAC architecture. |
| **Text Processing** | `FishTokenizer`, `Conversation`, `Message` | Tokenize text, manage multimodal content, and handle multi-turn dialogue structures. |

Sources: [fish_speech/models/text2semantic/llama.py:86-93](), [fish_speech/models/dac/modded_dac.py:10-25](), [fish_speech/tokenizer.py:55-58]()

## High-Level Component Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        Text["Input Text"]
        RefAudio["Reference Audio<br/>(optional)"]
    end
    
    subgraph "Text Processing Layer"
        FishTokenizer["FishTokenizer<br/>(tiktoken-based)"]
        Conversation["Conversation Builder<br/>(Message/ContentSequence)"]
    end
    
    subgraph "Text-to-Semantic Generation"
        BaseTransformer["BaseTransformer<br/>(Abstract base)"]
        NaiveTransformer["NaiveTransformer<br/>(Single-stage AR)"]
        DualARTransformer["DualARTransformer<br/>(Slow AR + Fast AR)"]
        
        BaseTransformer -.inherits.-> NaiveTransformer
        BaseTransformer -.inherits.-> DualARTransformer
    end
    
    subgraph "Audio Codec Layer"
        VQEncoder["DAC Encoder<br/>(Audio → Codes)"]
        DACDecoder["DAC Decoder<br/>(Codes → Waveform)"]
        Codebooks["10 Codebooks<br/>(RVQ structure)"]
        
        VQEncoder --> Codebooks
        Codebooks --> DACDecoder
    end
    
    Text --> FishTokenizer
    RefAudio --> VQEncoder
    
    FishTokenizer --> Conversation
    Conversation --> NaiveTransformer
    Conversation --> DualARTransformer
    
    NaiveTransformer --> Codebooks
    DualARTransformer --> Codebooks
    
    DACDecoder --> OutputAudio["Output Audio<br/>Waveform"]
```

**High-Level Component Flow**: Text is tokenized by `FishTokenizer` [fish_speech/tokenizer.py:55]() and structured into a `ContentSequence` [fish_speech/content_sequence.py:76](). Reference audio is encoded to VQ codes via the DAC encoder [fish_speech/models/dac/inference.py:88-91](). The transformer model generates semantic tokens using `decode_n_tokens` [fish_speech/models/text2semantic/inference.py:184](), which are then decoded back to audio via the DAC decoder `model.from_indices` [fish_speech/models/dac/inference.py:112]().

Sources: [fish_speech/models/text2semantic/llama.py:249-828](), [fish_speech/content_sequence.py:76-85](), [fish_speech/models/dac/modded_dac.py:10-25](), [fish_speech/models/text2semantic/inference.py:184-222]()

## Text-to-Semantic Models

The text-to-semantic subsystem generates discrete semantic tokens from text input. It consists of transformer-based model classes with a shared inheritance hierarchy.

### Model Class Hierarchy

```mermaid
graph TB
    BaseModelArgs["BaseModelArgs<br/>(dataclass)"]
    NaiveModelArgs["NaiveModelArgs<br/>(model_type='naive')"]
    DualARModelArgs["DualARModelArgs<br/>(model_type='dual_ar')"]
    
    BaseTransformer["BaseTransformer<br/>(nn.Module)"]
    NaiveTransformer["NaiveTransformer<br/>(Single-stage codebook)"]
    DualARTransformer["DualARTransformer<br/>(Slow AR + Fast AR)"]
    
    BaseModelArgs -.config.-> BaseTransformer
    NaiveModelArgs -.config.-> NaiveTransformer
    DualARModelArgs -.config.-> DualARTransformer
    
    BaseModelArgs --> NaiveModelArgs
    BaseModelArgs --> DualARModelArgs
    
    BaseTransformer --> NaiveTransformer
    BaseTransformer --> DualARTransformer
```

**Model Architecture Hierarchy**: All models inherit from `BaseTransformer` [fish_speech/models/text2semantic/llama.py:249]() and use corresponding configuration dataclasses derived from `BaseModelArgs`. The `BaseModelArgs.from_pretrained` method dynamically selects the class based on `model_type`, including support for remapping `fish_qwen3_omni` configurations [fish_speech/models/text2semantic/llama.py:75-93]().

Sources: [fish_speech/models/text2semantic/llama.py:28-194](), [fish_speech/models/text2semantic/llama.py:249-828]()

### Configuration Structure

The configuration system uses dataclasses to define model hyperparameters:

| Configuration Class | Model Type | Key Parameters |
|-------------------|-----------|----------------|
| `BaseModelArgs` | Base configuration | `vocab_size`, `n_layer`, `dim`, `codebook_size`, `num_codebooks` |
| `NaiveModelArgs` | `"naive"` | Inherits all base parameters [fish_speech/models/text2semantic/llama.py:151-152](). |
| `DualARModelArgs` | `"dual_ar"` | Adds `n_fast_layer`, `fast_dim`, `fast_n_head` [fish_speech/models/text2semantic/llama.py:156-167](). |

**Key Configuration Parameters**:
- `vocab_size`: Text token vocabulary size (default: 32000) [fish_speech/models/text2semantic/llama.py:31]().
- `codebook_size`: VQ codebook vocabulary per layer (default: 160) [fish_speech/models/text2semantic/llama.py:48]().
- `num_codebooks`: Number of RVQ layers (default: 4) [fish_speech/models/text2semantic/llama.py:49]().
- `semantic_begin_id` / `semantic_end_id`: Token IDs marking the semantic token range [fish_speech/models/text2semantic/llama.py:51-52]().

Sources: [fish_speech/models/text2semantic/llama.py:27-194]()

## Audio Codec System

The audio codec provides bidirectional transformation between continuous audio waveforms and discrete token sequences using a modified DAC (Descript Audio Codec) architecture [fish_speech/models/dac/modded_dac.py:10]().

### Codec Architecture

```mermaid
graph LR
    Audio["Audio Waveform"]
    
    subgraph "Encoder Path"
        DACEncoder["DAC Encoder<br/>(Snake1d activation)"]
        VQQuantizer["VQ Quantizer<br/>(10 Codebooks)"]
    end
    
    subgraph "Decoder Path"
        DACDecoder["DAC Decoder<br/>(WNConvTranspose1d)"]
    end
    
    Codes["VQ Codes<br/>(.npy format)<br/>Shape: (T, 10)"]
    
    Audio --> DACEncoder
    DACEncoder --> VQQuantizer
    VQQuantizer --> Codes
    Codes --> DACDecoder
    DACDecoder --> Audio
```

**Codec Data Flow**: Audio is encoded through convolutional layers with `Snake1d` activations [fish_speech/models/dac/modded_dac.py:11](), quantized to multiple codebook indices via the `RVQ` module, and reconstructed using `WNConvTranspose1d` layers. Inference is handled by the `load_model` utility [fish_speech/models/dac/inference.py:23]().

Sources: [fish_speech/models/dac/modded_dac.py:1-112](), [fish_speech/models/dac/inference.py:88-122]()

## Text Processing Pipeline

The text processing layer converts raw text and reference audio into structured inputs for the transformer models.

### FishTokenizer

The system utilizes `FishTokenizer`, which wraps `AutoTokenizer` and manages semantic token mapping [fish_speech/tokenizer.py:55-58](). It identifies the range of semantic tokens in the vocabulary (e.g., `<|semantic:0|>`) to facilitate audio synthesis [fish_speech/tokenizer.py:35-36]().

Sources: [fish_speech/tokenizer.py:14-52]()

### Conversation and Message Structures

The system uses structured representations for multi-turn and multi-modal inputs:

- `ContentSequence`: A flexible sequence of content parts (`TextPart`, `VQPart`, `AudioPart`) supporting interleaved formats [fish_speech/content_sequence.py:76-85]().
- `Message`: Represents a single turn in a conversation with a specific `role` (system, user, assistant) and optional modality tags [fish_speech/conversation.py:20-26]().
- `Conversation`: Manages a collection of `Message` objects and handles their encoding into model-ready tensors using `_build_content_sequence` [fish_speech/conversation.py:33-42]().

Sources: [fish_speech/content_sequence.py:24-61](), [fish_speech/conversation.py:8-16]()

## Training and Optimization

### Training Integration

The `TextToSemantic` class is a `LightningModule` that handles the core training logic [fish_speech/models/text2semantic/lit_module.py:16-25]():
- **Loss Calculation**: Combines `base_loss` (cross-entropy on the first semantic token) and `semantic_loss` (cross-entropy on residual codebooks) [fish_speech/models/text2semantic/lit_module.py:128-147]().
- **Optimizer Setup**: Configures weight decay specifically for non-bias and non-norm parameters [fish_speech/models/text2semantic/lit_module.py:43-73]().
- **LoRA Support**: Capability to save only LoRA parameters during checkpointing via `on_save_checkpoint` [fish_speech/models/text2semantic/lit_module.py:32-41]().

Sources: [fish_speech/models/text2semantic/lit_module.py:1-211](), [fish_speech/train.py:57-58]()

---

# Page: Text-to-Semantic Models

# Text-to-Semantic Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fish_speech/callbacks/__init__.py
- fish_speech/callbacks/grad_norm.py
- fish_speech/callbacks/progress_bar.py
- fish_speech/configs/base.yaml
- fish_speech/configs/lora/r_32_alpha_16_fast.yaml
- fish_speech/models/text2semantic/__init__.py
- fish_speech/models/text2semantic/lit_module.py
- fish_speech/models/text2semantic/llama.py
- fish_speech/models/text2semantic/lora.py
- fish_speech/train.py

</details>



This page documents the text-to-semantic transformer models that form the core of the Fish Speech system. These models convert text input into semantic tokens, which are then decoded into audio by the VQ-GAN/DAC models.

## Model Architecture Overview

The text-to-semantic models use transformer architectures based on the LLaMA design, with modifications for handling both text tokens and codebook embeddings. The system supports two main model variants:

| Model Type | Description | Key Features |
|------------|-------------|--------------|
| `NaiveTransformer` | Simple single-path transformer | Direct text-to-codebook generation [fish_speech/models/text2semantic/llama.py:151-153]() |
| `DualARTransformer` | Dual autoregressive transformer | Fast/slow path architecture for efficiency [fish_speech/models/text2semantic/llama.py:156-167]() |

**Text-to-Semantic Processing Pipeline with Code Entities**

```mermaid
graph LR
    TextInput["Text Input"] --> FishTokenizer["FishTokenizer.get_token_id()"]
    RefAudio["Reference Audio"] --> VQPart["VQPart"]
    
    FishTokenizer --> ContentSequence["ContentSequence"]
    VQPart --> ContentSequence
    
    ContentSequence --> embed["BaseTransformer.embed()"]
    embed --> TransformerBlocks["layers: nn.ModuleList[TransformerBlock]"]
    TransformerBlocks --> RMSNorm["norm: RMSNorm"]
    
    subgraph "Model Variants"
        RMSNorm --> NaiveTransformer["NaiveTransformer.forward()"]
        RMSNorm --> DualARTransformer["DualARTransformer.forward()"]
    end
    
    subgraph "Output Layers"
        NaiveTransformer --> codebook_output["codebook_output: nn.Linear"]
        DualARTransformer --> fast_output["fast_output: nn.Linear"]
    end
    
    codebook_output --> SemanticCodes["Semantic VQ Codes"]
    fast_output --> SemanticCodes
```

Sources: [fish_speech/models/text2semantic/llama.py:521-525](), [fish_speech/models/text2semantic/llama.py:567-571](), [fish_speech/models/text2semantic/lit_module.py:11-12]()

## Configuration Classes

The models use dataclass-based configuration with inheritance to support different model variants. The `BaseModelArgs` class serves as the foundation, providing shared parameters for both `NaiveModelArgs` and `DualARModelArgs`.

**Model Configuration Class Hierarchy**

```mermaid
graph TB
    BaseModelArgs["@dataclass BaseModelArgs"] --> from_pretrained["BaseModelArgs.from_pretrained()"]
    BaseModelArgs --> NaiveModelArgs["@dataclass NaiveModelArgs"]
    BaseModelArgs --> DualARModelArgs["@dataclass DualARModelArgs"]
    
    subgraph "BaseModelArgs Attributes"
        model_type["model_type: str = 'base'"]
        vocab_size["vocab_size: int = 32000"]
        n_layer["n_layer: int = 32"]
        n_head["n_head: int = 32"]
        dim["dim: int = 4096"]
        codebook_size["codebook_size: int = 160"]
        num_codebooks["num_codebooks: int = 4"]
        max_seq_len["max_seq_len: int = 2048"]
    end
    
    subgraph "DualARModelArgs Extensions"
        model_type_dual["model_type: str = 'dual_ar'"]
        n_fast_layer["n_fast_layer: int = 4"]
        fast_dim["fast_dim: int | None = None"]
        fast_n_head["fast_n_head: int | None = None"]
        fast_intermediate_size["fast_intermediate_size: int | None = None"]
    end
    
    BaseModelArgs --> model_type
    BaseModelArgs --> vocab_size
    BaseModelArgs --> n_layer
    BaseModelArgs --> n_head
    BaseModelArgs --> dim
    BaseModelArgs --> codebook_size
    BaseModelArgs --> num_codebooks
    BaseModelArgs --> max_seq_len
    
    DualARModelArgs --> model_type_dual
    DualARModelArgs --> n_fast_layer
    DualARModelArgs --> fast_dim
    DualARModelArgs --> fast_n_head
    DualARModelArgs --> fast_intermediate_size
```

Sources: [fish_speech/models/text2semantic/llama.py:28-63](), [fish_speech/models/text2semantic/llama.py:151-167]()

### Configuration Loading and Validation

The configuration system supports automatic model type detection and parameter validation. The `from_pretrained` static method reads a `config.json` file and determines which configuration subclass to instantiate. It also handles mapping from `fish_qwen3_omni` configurations to the internal `DualARModelArgs` format [fish_speech/models/text2semantic/llama.py:90-91]().

The `_from_fish_qwen3_omni` method specifically remaps keys from the Qwen3-style configuration (e.g., `text_config` and `audio_decoder_config`) into the flat structure required by `DualARModelArgs` [fish_speech/models/text2semantic/llama.py:102-143]().

### Key Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `vocab_size` | 32000 | Size of text vocabulary [fish_speech/models/text2semantic/llama.py:31]() |
| `n_layer` | 32 | Number of transformer layers [fish_speech/models/text2semantic/llama.py:32]() |
| `n_head` | 32 | Number of attention heads [fish_speech/models/text2semantic/llama.py:33]() |
| `dim` | 4096 | Model dimension [fish_speech/models/text2semantic/llama.py:34]() |
| `codebook_size` | 160 | Size of each codebook [fish_speech/models/text2semantic/llama.py:48]() |
| `num_codebooks` | 4 | Number of codebooks for VQ tokens [fish_speech/models/text2semantic/llama.py:49]() |
| `max_seq_len` | 2048 | Maximum sequence length [fish_speech/models/text2semantic/llama.py:40]() |

Sources: [fish_speech/models/text2semantic/llama.py:28-63]()

## BaseTransformer Implementation

The `BaseTransformer` class provides the core transformer functionality shared by all model variants, including embedding management and the transformer block stack.

**BaseTransformer Class Architecture**

```mermaid
graph TB
    subgraph "Input Embeddings"
        inp["inp: Tensor"] --> embed_method["BaseTransformer.embed()"]
        embed_method --> embeddings["self.embeddings(inp[:, 0])"]
        embed_method --> codebook_embeddings["self.codebook_embeddings"]
        embeddings --> vq_embeds_sum["VQ Embeddings Sum"]
        codebook_embeddings --> vq_embeds_sum
    end
    
    subgraph "Transformer Core"
        vq_embeds_sum --> layers["self.layers: nn.ModuleList[TransformerBlock]"]
        layers --> TransformerBlock["TransformerBlock.forward()"]
        TransformerBlock --> Attention["self.attention: Attention"]
        TransformerBlock --> FeedForward["self.feed_forward: FeedForward"]
        TransformerBlock --> attention_norm["self.attention_norm: RMSNorm"]
        TransformerBlock --> ffn_norm["self.ffn_norm: RMSNorm"]
    end
    
    subgraph "Output Generation"
        layers --> norm["self.norm: RMSNorm"]
        norm --> output_layer["self.output: nn.Linear"]
        output_layer --> logits["BaseTransformerForwardResult.logits"]
    end
    
    subgraph "Generation Support"
        freqs_cis["self.freqs_cis: precompute_freqs_cis()"]
        causal_mask["self.causal_mask: torch.tril()"]
        KVCache["KVCache.update()"]
        
        Attention --> freqs_cis
        Attention --> causal_mask
        Attention --> KVCache
    end
```

Sources: [fish_speech/models/text2semantic/llama.py:218-403]()

### Key Components

#### Embedding Layer
The model combines text and codebook embeddings. The `embed` method handles the summation of multiple codebook embeddings for semantic tokens, optionally scaling them if `scale_codebook_embeddings` is enabled [fish_speech/models/text2semantic/llama.py:256-272]().

#### TransformerBlock
Each transformer layer consists of:
- `Attention`: Multi-head attention with RoPE (Rotary Positional Embeddings) [fish_speech/models/text2semantic/llama.py:749-841]().
- `FeedForward`: SiLU-based Gated Linear Unit (GLU) feed-forward network [fish_speech/models/text2semantic/llama.py:860-878]().
- `RMSNorm`: Root Mean Square Layer Normalization [fish_speech/models/text2semantic/llama.py:843-858]().

#### KVCache
Optimized key-value caching for autoregressive generation is implemented in the `KVCache` class, storing `k_cache` and `v_cache` as registered buffers [fish_speech/models/text2semantic/llama.py:196-204](). The `setup_caches` method in `BaseTransformer` handles the allocation of these buffers for the entire model depth [fish_speech/models/text2semantic/llama.py:228-254]().

## LoRA Support

Fish Speech implements Low-Rank Adaptation (LoRA) to enable efficient fine-tuning of large transformer models. The `setup_lora` function in `fish_speech/models/text2semantic/lora.py` dynamically replaces standard layers with LoRA-augmented versions [fish_speech/models/text2semantic/lora.py:32-106]().

- **Target Modules**: Supports targeting `attention`, `mlp`, `embeddings`, and `output` for both slow and fast transformer paths [fish_speech/models/text2semantic/lora.py:11-17]().
- **Parameter Management**: The `mark_only_lora_as_trainable` function ensures only LoRA weights are updated during training [fish_speech/models/text2semantic/lora.py:105]().
- **Checkpointing**: The `TextToSemantic` Lightning module is configured to save only LoRA parameters if LoRA is detected in the state dict [fish_speech/models/text2semantic/lit_module.py:32-41]().

Sources: [fish_speech/models/text2semantic/lora.py:1-118](), [fish_speech/models/text2semantic/lit_module.py:32-41]()

## Training and Optimization

Training is managed via PyTorch Lightning through the `TextToSemantic` class [fish_speech/models/text2semantic/lit_module.py:16-27]().

- **Loss Functions**: Uses standard `F.cross_entropy` for both text tokens (`base_loss`) and semantic codebook tokens (`semantic_loss`) [fish_speech/models/text2semantic/lit_module.py:128-147]().
- **Gradient Monitoring**: Includes a `GradNormMonitor` callback to track gradient norms across sub-modules during training [fish_speech/callbacks/grad_norm.py:55-114]().
- **Optimization**: Supports weight decay exclusion for biases and normalization layers [fish_speech/models/text2semantic/lit_module.py:46-57]().

Sources: [fish_speech/models/text2semantic/lit_module.py:109-191](), [fish_speech/callbacks/grad_norm.py:55-114](), [fish_speech/train.py:57-58]()

---

# Page: Audio Codec (DAC/VQGAN)

# Audio Codec (DAC/VQGAN)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- fish_speech/configs/modded_dac_vq.yaml
- fish_speech/datasets/vqgan.py
- fish_speech/models/dac/modded_dac.py
- fish_speech/models/dac/rvq.py
- fish_speech/models/text2semantic/inference.py
- fish_speech/utils/spectrogram.py

</details>



## Purpose and Scope

The audio codec is a critical component in Fish Audio S2 that converts between raw audio waveforms and discrete token representations. This component uses a modified DAC (Descript Audio Codec) architecture with VQGAN (Vector Quantized Generative Adversarial Network) to encode audio into 10 parallel codebooks and decode them back to waveforms. The codec enables the text-to-semantic models to work with discrete representations rather than continuous spectrograms.

For information about how the text-to-semantic models consume codec tokens, see [Text-to-Semantic Models](#3.1). For the complete inference pipeline, see [Running Inference](#4.1).

---

## Architecture Overview

The codec follows an encoder-decoder architecture with residual vector quantization (RVQ) in the middle. Audio waveforms are compressed into discrete codes, which are then used by the TTS models and later reconstructed back into audio. The implementation utilizes a modified version of the Descript Audio Codec (`modded_dac.py`) featuring specialized layers like `Snake1d` for activation and weight-normalized convolutions.

**Codec Pipeline Architecture**

```mermaid
graph TB
    subgraph "Encoding Path [modded_dac.py]"
        RawAudio["Raw Audio Waveform<br/>sample_rate: 44100 Hz"]
        Encoder["Codec Encoder<br/>WNConv1d based"]
        VQ["Vector Quantization<br/>DownsampleResidualVectorQuantize"]
        Codes["Discrete Codes<br/>.npy format<br/>shape: (10, T)"]
        
        RawAudio --> Encoder
        Encoder --> VQ
        VQ --> Codes
    end
    
    subgraph "Decoding Path [modded_dac.py]"
        InputCodes["Input Codes<br/>(10, T)"]
        Decoder["Codec Decoder<br/>WNConvTranspose1d"]
        OutputAudio["Reconstructed Audio<br/>44100 Hz"]
        
        InputCodes --> Decoder
        Decoder --> OutputAudio
    end
    
    subgraph "TTS Training [lit_module.py]"
        Semantic["Semantic Codebook 0<br/>NaiveTransformer Token Logits"]
        Residual["Residual Codebooks 1-9<br/>NaiveTransformer Codebook Logits"]
        
        Semantic --> Loss["TextToSemantic._step"]
        Residual --> Loss
    end
```

**Sources:** [fish_speech/models/dac/modded_dac.py:1-17](), [fish_speech/configs/modded_dac_vq.yaml:1-10](), [fish_speech/models/text2semantic/lit_module.py:118-147]()

---

## Vector Quantization Structure

The codec uses a residual vector quantization (RVQ) scheme, typically configured with 10 codebooks (1 semantic + 9 residual). Each audio frame is represented by discrete token indices. The first codebook is designated as "semantic" and is the primary target for the "Slow AR" or "Naive" transformer, while the remaining are "residual" and handled by the fast transformer layers.

| Codebook Index | Purpose | Target Loss in `TextToSemantic` | Details |
|---------------|---------|--------------|---------|
| 0 | Semantic codebook | `base_loss` (CrossEntropy) | Primary acoustic/semantic info |
| 1-9 | Residual codebooks | `semantic_loss` (CrossEntropy) | Fine-grained acoustic details |

The RVQ implementation in `DownsampleResidualVectorQuantize` supports hierarchical downsampling and uses a `WindowLimitedTransformer` as pre- and post-modules to refine latents.

**RVQ Token Structure**

```mermaid
graph LR
    subgraph "Quantization Logic [rvq.py]"
        RVQ["DownsampleResidualVectorQuantize"]
        Pre["pre_module: WindowLimitedTransformer"]
        Post["post_module: WindowLimitedTransformer"]
    end
    
    subgraph "Storage Format"
        NPY[".npy File<br/>shape: (num_codebooks, num_frames)<br/>dtype: int64"]
    end
    
    Pre --> RVQ
    RVQ --> Post
    Post --> NPY
```

**Sources:** [fish_speech/models/dac/rvq.py:204-214](), [fish_speech/configs/modded_dac_vq.yaml:22-51](), [fish_speech/models/text2semantic/lit_module.py:128-147]()

---

## Feature Extraction Process

The feature extraction process converts audio files to VQ token representations. This is a required preprocessing step before training. The `VQResult` dataclass is used to store the output of the quantization process.

### Key Components

#### `VQResult` Dataclass
[fish_speech/models/dac/modded_dac.py:19-26]() (and duplicated in [fish_speech/models/dac/rvq.py:195-202]())

Stores the results of the vector quantization:
- `z`: Quantized continuous representation.
- `codes`: Discrete indices for each codebook.
- `latents`: Intermediate latent representations.
- `codebook_loss` & `commitment_loss`: Quantization-specific training losses.

#### `Transformer` for Codec
[fish_speech/models/dac/modded_dac.py:97-171]()

A modified transformer architecture used within the codec, featuring:
- **Rotary Positional Embeddings (RoPE)**: Precomputed via `precompute_freqs_cis` [fish_speech/models/dac/modded_dac.py:108-112]().
- **KV Cache**: Managed by the `KVCache` class [fish_speech/models/dac/modded_dac.py:65-95]() for efficient sequence processing during inference.
- **RMSNorm**: For layer normalization [fish_speech/models/dac/modded_dac.py:105]().

#### `CausalWNConv1d` and `Snake1d`
The codec utilizes causal weight-normalized convolutions to maintain temporal order. `CausalConvNet` [fish_speech/models/dac/rvq.py:58-98]() ensures no future information leakage by applying specific padding [fish_speech/models/dac/rvq.py:81-88](). Activations are handled by `Snake1d` [fish_speech/models/dac/modded_dac.py:11](), which is known for its periodic inductive bias suitable for audio.

**Feature Extraction Workflow**

```mermaid
graph TB
    subgraph "Input Processing"
        Audio["Audio Signal"]
        Resample["Resample (e.g., 44.1kHz)"]
    end
    
    subgraph "Quantization [rvq.py]"
        Enc["Encoder CNN<br/>CausalConvNet"]
        Quant["DownsampleResidualVectorQuantize"]
        Result["VQResult Object"]
        
        Enc --> Quant
        Quant --> Result
    end
    
    subgraph "Storage"
        Codes["codes.npy<br/>(num_codebooks, T)"]
    end
    
    Audio --> Resample
    Resample --> Enc
    Result --> Codes
```

**Sources:** [fish_speech/models/dac/modded_dac.py:34-95](), [fish_speech/models/dac/rvq.py:58-98](), [fish_speech/models/dac/rvq.py:204-220](), [fish_speech/configs/modded_dac_vq.yaml:3-7]()

---

## Dataset and Data Loading

The `VQGANDataset` and associated components handle loading audio data during codec training.

### VQGANDataset
**Location:** [fish_speech/datasets/vqgan.py:16-76]()

Loads raw audio files from a filelist. It supports random slicing to a fixed number of frames (`slice_frames`) using `np.random.randint` [fish_speech/datasets/vqgan.py:51-54]() to ensure uniform batch sizes. It uses `librosa.load` to fetch audio at the specified `sample_rate` [fish_speech/datasets/vqgan.py:44]().

### VQGANCollator
**Location:** [fish_speech/datasets/vqgan.py:79-96]()

Collates variable-length audio samples into batches. It filters out `None` values [fish_speech/datasets/vqgan.py:81]() and pads all audio tensors in the batch to the length of the longest sample using `torch.nn.functional.pad` [fish_speech/datasets/vqgan.py:90]().

**Collation Logic**

```mermaid
graph LR
    subgraph "Input [VQGANDataset]"
        S1["Sample 1"]
        S2["Sample 2"]
    end
    
    subgraph "Collator [VQGANCollator]"
        Filter["Filter None"]
        MaxLen["audio_maxlen = audio_lengths.max()"]
        Pad["torch.nn.functional.pad"]
    end
    
    subgraph "Output"
        Batch["Batch Dict<br/>{'audios', 'audio_lengths'}"]
    end
    
    S1 --> Filter
    S2 --> Filter
    Filter --> MaxLen
    MaxLen --> Pad
    Pad --> Batch
```

**Sources:** [fish_speech/datasets/vqgan.py:41-65](), [fish_speech/datasets/vqgan.py:80-96]()

---

## Spectrogram Processing

The codec utilizes spectrogram utilities for audio analysis and loss computation during training.

### LinearSpectrogram
**Location:** [fish_speech/utils/spectrogram.py:7-59]()

Computes linear-scale spectrograms using Short-Time Fourier Transform (STFT). It applies reflection padding to the input audio [fish_speech/utils/spectrogram.py:31-38]() to ensure the output aligns with the hop length. The magnitude is calculated using the `pow2_sqrt` mode [fish_speech/utils/spectrogram.py:56-57]().

### LogMelSpectrogram
**Location:** [fish_speech/utils/spectrogram.py:62-124]()

Computes log-mel spectrograms by applying a mel filterbank (generated via `torchaudio.functional.melscale_fbanks` [fish_speech/utils/spectrogram.py:87-95]()) to linear spectrograms. The `compress` method uses `torch.log` with a clamp to prevent numerical instability [fish_speech/utils/spectrogram.py:102-103]().

**Spectrogram Pipeline**

```mermaid
graph TB
    subgraph "Input"
        Audio["Waveform Tensor"]
    end
    
    subgraph "Linear [LinearSpectrogram]"
        Pad["Reflection Pad"]
        STFT["torch.stft"]
        Mag["Magnitude Calculation (pow2_sqrt)"]
    end
    
    subgraph "Mel [LogMelSpectrogram]"
        MelScale["apply_mel_scale (MatMul)"]
        Log["compress (torch.log)"]
    end
    
    Audio --> Pad
    Pad --> STFT
    STFT --> Mag
    Mag --> MelScale
    MelScale --> Log
```

**Sources:** [fish_speech/utils/spectrogram.py:27-59](), [fish_speech/utils/spectrogram.py:111-124]()

---

## Training and Loss Functions

In the context of the larger system, the `TextToSemantic` Lightning module optimizes for the codec tokens.

### Cross-Entropy Loss
The model calculates two distinct cross-entropy losses during training:
1. **Base Loss**: Targetting the first codebook (semantic tokens) [fish_speech/models/text2semantic/lit_module.py:128-132]().
2. **Semantic Loss**: Targetting the residual codebooks (1 through `num_codebooks`) [fish_speech/models/text2semantic/lit_module.py:141-145]().

### Accuracy Monitoring
The system monitors Top-5 accuracy for the codebook predictions using the `get_accuracy` helper function [fish_speech/models/text2semantic/lit_module.py:193-204](), which masks out padding and ignore indices.

**Sources:** [fish_speech/models/text2semantic/lit_module.py:128-147](), [fish_speech/models/text2semantic/lit_module.py:180-189]()

---

# Page: Text Processing and Tokenization

# Text Processing and Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- API_FLAGS.txt
- fish_speech/content_sequence.py
- fish_speech/conversation.py
- fish_speech/inference_engine/__init__.py
- fish_speech/inference_engine/vq_manager.py
- fish_speech/models/dac/inference.py
- fish_speech/text/__init__.py
- fish_speech/text/clean.py
- fish_speech/tokenizer.py
- tools/api_server.py
- tools/server/model_utils.py
- tools/webui/__init__.py

</details>



This document explains the text processing and tokenization components in Fish Speech S2. The system uses a tiktoken-based tokenizer (`FishTokenizer`) combined with flexible multimodal data structures (`ContentSequence`, `Message`, `Conversation`) to handle interleaved text, audio, and semantic token sequences.

For information about the audio codec that generates VQ codes, see [Audio Codec (DAC/VQGAN)](#3.2). For the models that consume these tokenized sequences, see [Text-to-Semantic Models](#3.1).

## FishTokenizer (tiktoken-based)

The `FishTokenizer` class wraps a Hugging Face `AutoTokenizer` (typically Qwen2-based) to provide specialized tokenization for speech synthesis. It manages vocabulary, special tokens, and semantic token mappings.

### Tokenizer Initialization

```mermaid
flowchart TD
    ModelPath["model_path"] --> AutoTokenizer["AutoTokenizer.from_pretrained()"]
    AutoTokenizer --> HFTokenizer["self._tokenizer"]
    
    HFTokenizer --> GetVocab["get_vocab()"]
    GetVocab --> BuildMapping["Build semantic_id_to_token_id"]
    
    BuildMapping --> SemanticRange["semantic_begin_id<br/>semantic_end_id<br/>semantic_map_tensor"]
    
    SemanticTokenTemplate["SEMANTIC_TOKEN_TEMPLATE<br/>'<|semantic:{i}|>'"] --> BuildMapping
```

**FishTokenizer Initialization Flow**

Sources: [fish_speech/tokenizer.py:55-88]()

### Special Token System

The tokenizer manages several categories of special tokens defined in [fish_speech/tokenizer.py:14-52]():

| Category | Tokens | Purpose |
|----------|--------|---------|
| Control | `EOS_TOKEN`, `PAD_TOKEN` | Sequence boundaries and padding |
| Dialogue | `IM_START_TOKEN`, `IM_END_TOKEN` | Multi-turn conversation markers |
| Modality | `MODALITY_TEXT_TOKEN`, `MODALITY_VOICE_TOKEN`, `MODALITY_INTERLEAVE_TOKEN` | Content type indicators |
| Audio | `AUDIO_START_TOKEN`, `AUDIO_END_TOKEN`, `AUDIO_EMBED_TOKEN` | Audio boundary markers |
| Semantic | `<|semantic:0|>` through `<|semantic:4095|>` | VQ code representation (4096 tokens) |
| Phoneme | `PHONEME_START_TOKEN`, `PHONEME_END_TOKEN` | Phoneme boundaries (optional) |

### Semantic Token Mapping

The tokenizer creates a mapping from VQ code indices (0-4095) to token IDs. It calculates a `semantic_begin_id` and `semantic_end_id` to define the contiguous range of semantic tokens in the vocabulary [fish_speech/tokenizer.py:79-80]().

```python
# Conceptual mapping
semantic_id_to_token_id[code_idx] = vocab["<|semantic:{code_idx}|>"]
semantic_begin_id = min(all_semantic_token_ids)
semantic_end_id = max(all_semantic_token_ids)
```

This mapping is used when encoding VQ codes into token sequences. The `semantic_map_tensor` provides O(1) lookup for batch conversions [fish_speech/tokenizer.py:82-84]().

Sources: [fish_speech/tokenizer.py:58-88]()

### Tokenizer API

Key methods exposed by `FishTokenizer`:

| Method | Purpose | Notes |
|--------|---------|-------|
| `encode(text, add_special_tokens=False)` | Convert text to token IDs | Forces `allowed_special="all"` for tiktoken backends [fish_speech/tokenizer.py:112-113]() |
| `decode(tokens)` | Convert token IDs back to text | Wrapper around HF tokenizer [fish_speech/tokenizer.py:118-119]() |
| `get_token_id(token)` | Get ID for a specific token string | Uses `convert_tokens_to_ids()` [fish_speech/tokenizer.py:102-103]() |
| `vocab_size` | Total vocabulary size | Property accessor [fish_speech/tokenizer.py:90-92]() |
| `pad_token_id`, `eos_token_id` | Special token IDs | Property accessors [fish_speech/tokenizer.py:95-100]() |

Sources: [fish_speech/tokenizer.py:90-129]()

## Text Cleaning and Preprocessing

Before tokenization, text is processed to ensure consistency and remove unwanted characters. The `clean_text` function handles symbol normalization and emoji removal.

```mermaid
flowchart LR
    Input["Input Text"] --> Strip["strip()"]
    Strip --> SymbolMap["Replace Chinese Symbols<br/>(SYMBOLS_MAPPING)"]
    SymbolMap --> EmojiRem["Remove Emojis<br/>(EMOJI_REGEX)"]
    EmojiRem --> Punctuation["Deduplicate periods/commas"]
    Punctuation --> Output["Cleaned Text"]
```

**Text Cleaning Workflow**

Key cleaning steps include:
- Normalizing quotes and symbols (e.g., `‘` to `'`) [fish_speech/text/clean.py:3-10]().
- Removing a wide range of Unicode emojis and emoticons [fish_speech/text/clean.py:13-21]().
- Collapsing continuous commas or periods to prevent speech artifacts [fish_speech/text/clean.py:35]().

Sources: [fish_speech/text/clean.py:24-37]()

## Multimodal Content Structures

Fish Speech S2 uses a hierarchical system of data structures to represent multimodal sequences: `BasePart` subclasses for atomic content, `ContentSequence` for ordered parts, `Message` for role-based dialogue, and `Conversation` for multi-turn exchanges.

### Content Parts: BasePart Subclasses

Three types of content parts inherit from `BasePart`:

```mermaid
classDiagram
    class BasePart {
        +type: str | None
        +cal_loss: bool
    }
    
    class TextPart {
        +type = "text"
        +text: str | None
        +tokens: list[int] | None
        +cal_loss: bool
        __post_init__()
    }
    
    class VQPart {
        +type = "vq"
        +codes: torch.Tensor
        +cal_loss: bool
        __post_init__()
    }
    
    class AudioPart {
        +type = "audio"
        +features: torch.Tensor
        +cal_loss: bool
        __post_init__()
    }
    
    BasePart <|-- TextPart
    BasePart <|-- VQPart
    BasePart <|-- AudioPart
```

**Content Part Class Hierarchy**

| Part Type | Data Field | Encoding Behavior |
|-----------|------------|-------------------|
| `TextPart` | `text` or `tokens` | Tokenized via `FishTokenizer.encode()` [fish_speech/content_sequence.py:196]() |
| `VQPart` | `codes` (Tensor, shape `[num_codebooks, T]`) | First codebook mapped to semantic token IDs [fish_speech/content_sequence.py:209]() |
| `AudioPart` | `features` (Tensor) | Preserved as audio features [fish_speech/content_sequence.py:55]() |

The `cal_loss` flag controls whether tokens from this part contribute to training loss [fish_speech/content_sequence.py:27]().

Sources: [fish_speech/content_sequence.py:24-60]()

### ContentSequence: Ordered Multimodal Parts

`ContentSequence` represents an ordered list of `BasePart` objects with optional modality markers:

```mermaid
flowchart LR
    Parts["parts: list[BasePart]"] --> ContentSeq["ContentSequence"]
    Modality["modality:<br/>'text' | 'voice' | 'interleave'"] --> ContentSeq
    Metadata["metadata: dict"] --> ContentSeq
    
    ContentSeq --> ModalityToken["Auto-prepend modality token<br/>if not present"]
    ContentSeq --> Append["append(part, add_end, speaker)"]
    ContentSeq --> Encode["encode(tokenizer) → EncodedMessage"]
    ContentSeq --> EncodeInf["encode_for_inference() → tensors"]
```

**ContentSequence Structure and Methods**

Key methods:
- `append(part_or_parts, add_end=False, speaker=None)`: Add parts with optional speaker tags and `IM_END_TOKEN` [fish_speech/content_sequence.py:121-153]()
- `encode(tokenizer, add_shift=True, ignore_loss_tokens=[])`: Convert to `EncodedMessage` for training [fish_speech/content_sequence.py:154-280]()
- `encode_for_inference(tokenizer, num_codebooks)`: Convert to tensor format for inference [fish_speech/content_sequence.py:282-324]()

Sources: [fish_speech/content_sequence.py:75-324]()

### Message: Role-Based Content

The `Message` dataclass wraps a list of parts with role and formatting metadata:

```mermaid
classDiagram
    class Message {
        +role: "system" | "user" | "assistant"
        +parts: list[BasePart]
        +add_im_start: bool = True
        +add_im_end: bool = True
        +cal_loss: bool = False
        +modality: "text" | "voice" | "interleave" | None
        +ignore_im_start_loss: bool = True
    }
    
    Message --> BasePart : contains
```

**Message Dataclass Structure**

A `Message` automatically adds conversation formatting during `Conversation` building:
- If `add_im_start=True`: Prepends `<|im_start|>{role}\n{modality_token}` [fish_speech/conversation.py:50-59]()
- If `add_im_end=True`: Appends `<|im_end|>\n` [fish_speech/conversation.py:72-75]()
- `cal_loss` propagates to all parts if not individually set [fish_speech/conversation.py:64-67]()

Sources: [fish_speech/conversation.py:19-30]()

### Conversation: Multi-Turn Dialogue

`Conversation` manages a sequence of `Message` objects and converts them to a unified `ContentSequence`:

```mermaid
flowchart TD
    Messages["messages:<br/>list[Message]"] --> Conv["Conversation"]
    
    Conv --> BuildSeq["_build_content_sequence()"]
    BuildSeq --> FlattenParts["Flatten all Message.parts<br/>with im_start/im_end"]
    FlattenParts --> ContentSeq["ContentSequence"]
    
    Conv --> Encode["encode(tokenizer)"]
    Conv --> EncodeInf["encode_for_inference(tokenizer)"]
    Conv --> Visualize["visualize(tokenizer)"]
    
    Encode --> EncodedMessage["EncodedMessage"]
    EncodeInf --> Tensors["Tensor format"]
```

**Conversation Processing Flow**

The `_build_content_sequence` method flattens the message list into a single sequence of parts while handling role markers and loss calculation inheritance [fish_speech/conversation.py:39-77]().

Sources: [fish_speech/conversation.py:32-144]()

## Token Encoding Strategies

The encoding process converts multimodal `ContentSequence` or `Conversation` objects into tensors for model consumption. There are two primary encoding paths: training encoding and inference encoding.

### Training Encoding: ContentSequence.encode()

The `encode()` method produces `EncodedMessage` with full metadata for training:

```mermaid
flowchart TD
    ContentSeq["ContentSequence.parts"] --> IterParts["Iterate parts"]
    
    IterParts --> TextBranch["TextPart"]
    IterParts --> VQBranch["VQPart"]
    IterParts --> AudioBranch["AudioPart"]
    
    TextBranch --> EncodeText["tokenizer.encode(text)"]
    VQBranch --> EncodeVQ["codes[0] + semantic_begin_id"]
    AudioBranch --> EncodeAudio["Feature tensor"]
    
    EncodeText --> AllTokens["all_tokens list"]
    EncodeVQ --> AllTokens
    EncodeVQ --> VQParts["vq_parts list"]
    EncodeAudio --> AllTokens
    
    AllTokens --> Concat["torch.cat()"]
    Concat --> Shift["Apply add_shift<br/>(tokens[:-1], labels[1:])"]
    Shift --> IgnoreLoss["Mask ignore_loss_tokens"]
    IgnoreLoss --> EncodedMsg["EncodedMessage"]
```

**Training Encoding Pipeline**

#### VQ Code Encoding

VQ codes are encoded using vectorized offset arithmetic [fish_speech/content_sequence.py:201-212]():

```python
# Efficient vectorized mapping
curr_codes = part.codes.clone().to(torch.int)  # Shape: [num_codebooks, T]
tokens = (curr_codes[0] + tokenizer.semantic_begin_id).to(torch.long)
```

This assumes semantic tokens are contiguous in the vocabulary (a DualAR requirement), enabling O(1) batch conversion instead of dictionary lookups.

#### Label Generation

Labels are set based on the `cal_loss` flag [fish_speech/content_sequence.py:255-263]():
- If `part.cal_loss=True`: `labels = tokens.clone()`
- If `part.cal_loss=False`: `labels = torch.full_like(tokens, -100)`

The `-100` value is ignored by PyTorch's `CrossEntropyLoss`.

Sources: [fish_speech/content_sequence.py:154-280]()

### Inference Encoding: encode_for_inference()

For inference, sequences are encoded into a compact tensor format [fish_speech/content_sequence.py:282-324]():

```mermaid
flowchart TD
    ContentSeq["ContentSequence"] --> EncodeBase["encode(add_shift=False)"]
    EncodeBase --> EncodedMsg["EncodedMessage"]
    
    EncodedMsg --> InitValues["values = zeros(num_codebooks+1, len)"]
    EncodedMsg --> SetTokens["values[0] = encoded.tokens"]
    
    VQParts["encoded.vq_parts"] --> ConcatVQ["torch.cat(vq_parts, dim=1)"]
    ConcatVQ --> FillCodes["values[1:, vq_mask] = codes"]
    
    AudioParts["encoded.audio_parts"] --> ConcatAudio["torch.cat(audio_parts)"]
    
    FillCodes --> ReturnTuple["(values, audio_masks, audio_parts)"]
    ConcatAudio --> ReturnTuple
```

**Inference Encoding Pipeline**

The output tensor has shape `[num_codebooks + 1, sequence_length]` where:
- `values[0]` = main token IDs (text and semantic begin IDs)
- `values[1:]` = VQ codes at semantic positions, zeros elsewhere [fish_speech/content_sequence.py:314-315]().

Sources: [fish_speech/content_sequence.py:282-324]()

### EncodedMessage Structure

The `EncodedMessage` dataclass [fish_speech/content_sequence.py:62-73]() contains:

| Field | Type | Purpose |
|-------|------|---------|
| `tokens` | `torch.Tensor` | Token IDs for model input |
| `labels` | `torch.Tensor` | Target token IDs (with -100 for no-loss positions) |
| `vq_mask_tokens` | `torch.Tensor` | Boolean mask for VQ positions in tokens |
| `vq_mask_labels` | `torch.Tensor` | Boolean mask for VQ positions in labels |
| `vq_parts` | `list[torch.Tensor]` | Original VQ code tensors |
| `vq_require_losses` | `torch.Tensor` | Which VQ parts need loss calculation |
| `audio_parts` | `list[torch.Tensor]` | Audio feature tensors |
| `audio_masks` | `torch.Tensor` | Boolean mask for audio positions |
| `metadata` | `dict` | Optional metadata |

Sources: [fish_speech/content_sequence.py:62-73]()

## Advanced Text Processing Features

### Audio to VQ Processing

Before tokenization for synthesis, audio files are converted to VQ indices using the audio codec model [fish_speech/models/dac/inference.py:88-91]().

```python
# VQ Encoder process
audio, sr = torchaudio.load(str(input_path))
audio = torchaudio.functional.resample(audio, sr, model.sample_rate)
indices, _ = model.encode(audio[None], audio_lengths)
```

These indices are then wrapped in a `VQPart` for inclusion in a `ContentSequence` or `Message`.

Sources: [fish_speech/models/dac/inference.py:77-98]()

### Batch Encoding Utilities

For performance, the system includes utilities for batch encoding audio features. The `batch_encode` function pads multiple audio tensors to a uniform length before encoding them through the model [tools/server/model_utils.py:17-48]().

### Loss Calculation Control

Each content part supports the `cal_loss` flag to control whether tokens contribute to training loss, enabling sophisticated fine-tuning scenarios where only specific portions of multimodal sequences are optimized [fish_speech/content_sequence.py:27]().

### Speaker Token Management

The `ContentSequence.append()` method supports automatic speaker token insertion (`<|speaker:{id}|>`) for multi-speaker scenarios and conversation modeling [fish_speech/content_sequence.py:141-143]().

Sources: [fish_speech/content_sequence.py:121-152]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/en/inference.md
- docs/ja/inference.md
- docs/ko/inference.md
- docs/pt/inference.md
- docs/zh/inference.md
- inference.ipynb
- mkdocs.yml
- pyproject.toml
- uv.lock

</details>



This document provides practical instructions for using the Fish Speech TTS system across its various interfaces and deployment methods. It covers the complete workflow from model setup to audio generation, data preparation, and model fine-tuning.

For detailed information about installing dependencies and setting up the environment, see [Installation and Setup](#2). For specific interface documentation, see [User Interfaces](#5).

## Usage Methods Overview

Fish Speech supports multiple usage patterns designed for different scenarios and technical requirements. The system bridges natural language processing with specialized code entities for audio synthesis.

### System Workflow Diagram
This diagram illustrates the relationship between user-facing scripts and the underlying model components.

```mermaid
graph TB
    User["User Input<br/>Text + Reference Audio"] --> CLI["Command Line Interface<br/>3-Step Process"]
    User --> WebUI["Web Interfaces<br/>Gradio / Awesome WebUI"]
    User --> API["HTTP API Server<br/>tools/api_server.py"]
    
    CLI --> T2S_Inf["fish_speech.models.text2semantic.inference"]
    CLI --> DAC_Inf["fish_speech.models.dac.inference"]
    
    WebUI --> ModelMgr["ModelManager<br/>tools/api_server.py"]
    API --> ModelMgr
    
    ModelMgr --> Checkpoints["checkpoints/s2-pro/"]
    T2S_Inf --> Checkpoints
    DAC_Inf --> Checkpoints
    
    T2S_Inf --> SemanticCodes["codes_N.npy files"]
    SemanticCodes --> DAC_Inf
    DAC_Inf --> AudioOut["fake.wav output"]
```

**Sources:** [docs/en/inference.md:1-98](), [docs/zh/inference.md:1-98](), [tools/api_server.py]()

## Model Checkpoints and Setup

### Required Model Files

The system requires downloading model weights before use. Common variants include `s2-pro` and `openaudio-s1-mini` [inference.ipynb:64-64]().

```bash
hf download fishaudio/s2-pro --local-dir checkpoints/s2-pro
```

| File | Purpose | Location |
|------|---------|----------|
| `model.pth` | Text-to-semantic LLaMA model weights | `checkpoints/s2-pro/model.pth` |
| `codec.pth` | VQ-GAN audio codec weights | `checkpoints/s2-pro/codec.pth` |
| Config files | Model architecture definitions | `checkpoints/s2-pro/` |

### Hardware Requirements

- **VRAM:** At least 24GB recommended for inference [docs/en/inference.md:3-3]().
- **Acceleration:** Use `sglang` for optimized inference or the `--compile` flag for CUDA kernel fusion to achieve up to 10x speedup [docs/en/inference.md:41-42](), [inference.ipynb:73-73]().
- **Precision:** Use `--half` for GPUs that do not support `bf16` [docs/en/inference.md:45-45]().

**Sources:** [docs/en/inference.md:1-12](), [docs/zh/inference.md:1-12](), [inference.ipynb:51-66]()

## Running Inference

Inference can be performed via the Command Line Interface (CLI) in a three-step pipeline or through user-friendly Web interfaces.

### Command Line Interface (CLI)
The CLI workflow exposes the internal model architecture:
1.  **VQ Extraction:** Convert reference audio to VQ tokens using `fish_speech/models/dac/inference.py` [docs/en/inference.md:21-24]().
2.  **Semantic Generation:** Generate semantic tokens from text using `fish_speech/models/text2semantic/inference.py` [docs/en/inference.md:31-36]().
3.  **Audio Decoding:** Synthesize final audio from semantic tokens using the DAC model again [docs/en/inference.md:50-52]().

### Web Interfaces
- **Gradio WebUI:** Legacy interface for compatibility, launched via `tools/run_webui.py` [docs/en/inference.md:58-64]().
- **Awesome WebUI:** Modern TypeScript/React interface. Requires building with `npm` and running `tools/api_server.py` as the backend [docs/en/inference.md:66-98]().

For a step-by-step guide, see [Running Inference](#4.1).

**Sources:** [docs/en/inference.md:13-98](), [docs/zh/inference.md:13-98](), [inference.ipynb:96-191]()

## Training and Fine-tuning

Fish Speech supports fine-tuning the LLaMA (text-to-semantic) component to improve performance on specific datasets or speaker patterns.

### Fine-tuning Workflow
1.  **Configuration:** Uses Lightning configuration files such as `text2semantic_finetune.yaml`.
2.  **Efficiency:** Supports LoRA fine-tuning for memory efficiency via configurations like `r_8_alpha_16.yaml`.
3.  **Post-Processing:** LoRA weights are typically merged back into base weights before production deployment.

For details on optimizer setup and reinforcement learning alignment (GRPO), see [Training and Fine-tuning](#4.2).

**Sources:** [pyproject.toml:21-22](), [pyproject.toml:34-34]()

## Data Preparation

Preparing high-quality data is critical for successful training. The workflow involves organizing audio, extracting features, and packing them into efficient formats.

### Preparation Pipeline
The following diagram maps the data processing stages to the specific scripts responsible for execution.

```mermaid
flowchart LR
    Audio["Audio Files<br/>(.wav, .mp3, .flac)"] --> Norm["Loudness Norm<br/>fish-audio-preprocess"]
    Norm --> VQ["VQ Extraction<br/>extract_vq.py"]
    VQ --> NPY[".npy Files"]
    NPY --> Pack["Protobuf Packing<br/>build_dataset.py"]
    Labels[".lab Transcription"] --> Pack
    Pack --> Protos[".protos Shards"]

    subgraph Scripts ["Code Entity Space"]
        VQ_Script["tools/vqgan/extract_vq.py"]
        Build_Script["tools/llama/build_dataset.py"]
    end

    VQ -.-> VQ_Script
    Pack -.-> Build_Script
```

### Key Tools
- **`extract_vq.py`**: Batch processes audio folders to extract VQ tokens into `.npy` files.
- **`build_dataset.py`**: Combines `.npy` features and `.lab` text files into serialized protobuf shards (`.protos`) for training.
- **`create_train_split.py`**: Handles dataset splitting into training and validation sets.

For detailed data organization and cleaning steps, see [Data Preparation](#4.3).

**Sources:** [pyproject.toml:16-20](), [pyproject.toml:45-46](), [tool.setuptools:127-128]()

---

# Page: Running Inference

# Running Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- API_FLAGS.txt
- docs/en/inference.md
- docs/ja/inference.md
- docs/ko/inference.md
- docs/pt/inference.md
- docs/zh/inference.md
- fish_speech/content_sequence.py
- fish_speech/conversation.py
- fish_speech/models/dac/inference.py
- fish_speech/models/dac/modded_dac.py
- fish_speech/models/text2semantic/inference.py
- fish_speech/tokenizer.py
- mkdocs.yml

</details>



This page provides a step-by-step guide to generating speech using Fish Audio S2's command-line inference tools. It covers the complete pipeline from text input to synthesized audio output, including optional voice cloning using reference audio.

For information about using the graphical web interface, see **5.2 Web UI (Gradio and React)**. For programmatic API access, see **5.3 API Server**. For details on the underlying model architecture, see **1.1 System Architecture**.

## Overview

Inference in Fish Audio S2 refers to the process of generating speech from text input. The system uses a three-stage pipeline:

1.  **VQ Encoding** (optional): Convert reference audio to discrete VQ codes for voice cloning.
2.  **Semantic Generation**: Use the `DualARTransformer` [fish_speech/models/text2semantic/llama.py:38]() to generate semantic tokens from text.
3.  **Audio Synthesis**: Decode semantic tokens to waveform using the DAC codec.

The inference process can operate in two modes:
*   **Random voice**: The model generates speech with a randomly selected voice timbre.
*   **Voice cloning**: Using reference audio to match a specific voice timbre.

**Sources:** [docs/en/inference.md:1-59](), [docs/zh/inference.md:1-59]()

## System Requirements

Fish Audio S2 models require significant GPU memory for inference. We recommend using a GPU with at least 24GB of VRAM [docs/en/inference.md:3]().

| Component | Minimum VRAM | Recommended VRAM |
| :--- | :--- | :--- |
| Text2Semantic Model | 24GB | 32GB+ |
| DAC Codec | 4GB | 8GB |

For GPUs that do not support `bfloat16`, you may need to use the `--half` parameter to run in `float16` mode [docs/en/inference.md:45]().

**Sources:** [docs/en/inference.md:3-45](), [docs/zh/inference.md:3-45]()

## Inference Pipeline Architecture

The following diagram illustrates the complete inference pipeline and the key scripts involved:

**Figure 1: Inference Pipeline Flow**
```mermaid
graph TB
    subgraph "Input"
        RefAudio["Reference Audio<br/>(optional)<br/>test.wav"]
        Text["Input Text<br/>with speaker tags"]
    end
    
    subgraph "Stage 1: VQ Encoding"
        DACEncode["fish_speech/models/dac/inference.py<br/>-i test.wav<br/>--checkpoint-path codec.pth"]
        VQCodes["VQ Codes<br/>fake.npy<br/>(num_codebooks, T)"]
    end
    
    subgraph "Stage 2: Semantic Generation"
        T2SInfer["fish_speech/models/text2semantic/inference.py<br/>--text 'input text'<br/>--prompt-tokens fake.npy<br/>--checkpoint-path s2-pro/"]
        SemanticCodes["Semantic Codes<br/>codes_0.npy"]
    end
    
    subgraph "Stage 3: Audio Synthesis"
        DACDecode["fish_speech/models/dac/inference.py<br/>-i codes_0.npy"]
        OutputAudio["Output Audio<br/>fake.wav"]
    end
    
    RefAudio --> DACEncode
    DACEncode --> VQCodes
    VQCodes --> T2SInfer
    Text --> T2SInfer
    T2SInfer --> SemanticCodes
    SemanticCodes --> DACDecode
    DACDecode --> OutputAudio
```

**Sources:** [docs/en/inference.md:13-58](), [fish_speech/models/text2semantic/inference.py:1-222]()

## Downloading Model Weights

Before running inference, download the model checkpoints using Hugging Face Hub [docs/en/inference.md:10]():

```bash
hf download fishaudio/s2-pro --local-dir checkpoints/s2-pro
```

This downloads both the text-to-semantic model and the DAC codec to `checkpoints/s2-pro/`. The directory structure typically includes `codec.pth` for the audio codec [docs/en/inference.md:23]() and the LLM checkpoints like `openaudio-s1-mini` [API_FLAGS.txt:4]().

**Sources:** [docs/en/inference.md:5-11](), [API_FLAGS.txt:4-6]()

## Step-by-Step Inference Workflow

### Stage 1: Encoding Reference Audio (Optional)

If you want to clone a specific voice, first encode your reference audio to VQ tokens [docs/en/inference.md:18-24]():

```bash
python fish_speech/models/dac/inference.py \
    -i "test.wav" \
    --checkpoint-path "checkpoints/s2-pro/codec.pth"
```

**Key Parameters:**
*   `-i, --input-path`: Path to input audio file (supports wav, mp3, flac, etc.).
*   `--checkpoint-path`: Path to the DAC codec checkpoint.

**Output:**
*   `fake.npy`: VQ tokens as a numpy array.
*   `fake.wav`: Reconstructed audio for verification.

**Sources:** [docs/en/inference.md:18-26](), [docs/zh/inference.md:18-26]()

### Stage 2: Generating Semantic Tokens

Generate semantic tokens from text using the `DualARTransformer`:

```bash
python fish_speech/models/text2semantic/inference.py \
    --text "The text you want to convert" \
    --prompt-text "Your reference text" \
    --prompt-tokens "fake.npy" \
    --checkpoint-path "checkpoints/s2-pro"
```

**Key Parameters:**
*   `--text`: The input text to synthesize.
*   `--prompt-text`: Optional reference text matching the reference audio.
*   `--prompt-tokens`: Path to VQ tokens from Stage 1.
*   `--compile`: Enable `torch.compile` for faster inference [fish_speech/models/text2semantic/inference.py:35]().
*   `--half`: Use float16 for GPUs without `bf16` support [docs/en/inference.md:45]().

**Output:**
*   `codes_N.npy`: Semantic tokens where N is an integer starting from 0.

The generation logic in `fish_speech/models/text2semantic/inference.py` handles the dual-autoregressive process, using `decode_one_token_ar` [fish_speech/models/text2semantic/inference.py:96-182]() for the primary semantic token and subsequent codebooks.

**Sources:** [docs/en/inference.md:28-46](), [fish_speech/models/text2semantic/inference.py:96-222]()

### Stage 3: Decoding to Audio

Convert the generated semantic tokens back to an audio waveform [docs/en/inference.md:50-52]():

```bash
python fish_speech/models/dac/inference.py \
    -i "codes_0.npy"
```

**Output:**
*   `fake.wav`: Final synthesized audio.

**Sources:** [docs/en/inference.md:47-54](), [docs/zh/inference.md:47-54]()

## Performance Optimization

### torch.compile
Enable kernel fusion for significantly faster inference by adding the `--compile` flag. This is handled by setting `torch._inductor.config` options [fish_speech/models/text2semantic/inference.py:27-31]() and calling `torch.compile` on the model or inference functions.

### Repetition Aware Sampling (RAS)
To prevent the model from getting stuck in loops, the system implements Repetition Aware Sampling (RAS) [fish_speech/models/text2semantic/inference.py:49-51](). During decoding, if a token appears in the recent window [fish_speech/models/text2semantic/inference.py:135-144](), the system switches to a higher temperature sample (`RAS_HIGH_TEMP` = 1.0) to introduce variety [fish_speech/models/text2semantic/inference.py:49-51]().

**Sources:** [fish_speech/models/text2semantic/inference.py:49-144](), [docs/en/inference.md:41]()

## Data Flow and Code Entity Mapping

The following diagram bridges the logical inference steps with the actual code entities in the repository:

**Figure 2: Logical to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Input Handling"
        RawText["Raw Text"]
        Tokenizer["FishTokenizer<br/>fish_speech/tokenizer.py"]
    end
    
    subgraph "Semantic Generation"
        T2SInfer["inference.py<br/>fish_speech/models/text2semantic/"]
        DualAR["DualARTransformer<br/>fish_speech/models/text2semantic/llama.py"]
        Sampling["multinomial_sample_one_no_sync<br/>fish_speech/models/text2semantic/inference.py"]
    end
    
    subgraph "Acoustic Synthesis"
        DACInfer["inference.py<br/>fish_speech/models/dac/"]
        VQPart["VQPart<br/>fish_speech/content_sequence.py"]
    end
    
    RawText --> Tokenizer
    Tokenizer --> T2SInfer
    T2SInfer --> DualAR
    DualAR --> Sampling
    Sampling --> DACInfer
    DACInfer --> VQPart
```

**Key Code Entities:**
*   `multinomial_sample_one_no_sync`: Core sampling function used during token generation [fish_speech/models/text2semantic/inference.py:43-46]().
*   `decode_one_token_ar`: The core autoregressive loop for `DualARTransformer` [fish_speech/models/text2semantic/inference.py:96-182]().
*   `VQPart`: Data structure representing quantized audio features [fish_speech/content_sequence.py:31]().
*   `IM_END_TOKEN`: Special token used to signify the end of a message in the conversation [fish_speech/tokenizer.py:24]().

**Sources:** [fish_speech/models/text2semantic/inference.py:43-182](), [fish_speech/content_sequence.py:31](), [fish_speech/tokenizer.py:24]()

## Advanced Configuration

### Conversation and Message Handling
During inference, the `Conversation` [fish_speech/conversation.py:33]() class manages the sequence of `Message` [fish_speech/conversation.py:20]() objects. Each message can contain multiple parts, such as `TextPart` [fish_speech/content_sequence.py:41]() and `VQPart` [fish_speech/content_sequence.py:31](). The system uses `IM_START_TOKEN` and `IM_END_TOKEN` [fish_speech/conversation.py:16]() to delimit speaker turns and modalities.

### KV Cache Management
For efficient autoregressive generation, the system utilizes a `KVCache` [fish_speech/models/dac/modded_dac.py:65](). The cache is updated during each step of the transformer's forward pass via the `update` method [fish_speech/models/dac/modded_dac.py:74](), avoiding redundant computations for previously generated tokens.

**Sources:** [fish_speech/conversation.py:16-33](), [fish_speech/content_sequence.py:31-41](), [fish_speech/models/dac/modded_dac.py:65-86]()

---

# Page: Training and Fine-tuning

# Training and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/en/finetune.md
- docs/zh/finetune.md
- fish_speech/configs/lora/r_32_alpha_16_fast.yaml
- fish_speech/configs/lora/r_8_alpha_16.yaml
- fish_speech/configs/text2semantic_finetune.yaml
- fish_speech/datasets/semantic.py
- fish_speech/models/text2semantic/lit_module.py
- fish_speech/models/text2semantic/llama.py
- fish_speech/models/text2semantic/lora.py
- fish_speech/scheduler.py
- fish_speech/train.py
- tools/llama/eval_in_context.py
- tools/llama/merge_lora.py

</details>



This page covers training and fine-tuning Text-to-Semantic models in the Fish-Speech system. It focuses on the configuration, implementation, and best practices for customizing the `NaiveTransformer` and `DualARTransformer` models using PyTorch Lightning.

## Training Pipeline Overview

The training system utilizes PyTorch Lightning with Hydra configuration management. It supports full fine-tuning and memory-efficient LoRA (Low-Rank Adaptation). The pipeline is designed to handle the Dual-Autoregressive architecture, specifically targeting the `LLAMA` component for fine-tuning [docs/en/finetune.md:6-8]().

### System Data Flow and Entity Mapping

The following diagram bridges the natural language concepts of the training pipeline to the specific code entities implemented in the repository.

```mermaid
flowchart TD
    subgraph "Data Space"
        PB["Protocol Buffers (.protos)"]
        DS["AutoTextSemanticInstructionIterableDataset"]
        DM["SemanticDataModule"]
    end

    subgraph "Logic Space (Lightning)"
        TM["train.py :: train()"]
        LM["TextToSemantic :: LightningModule"]
        CB["ModelCheckpoint / LearningRateMonitor"]
    end

    subgraph "Model Space"
        BT["BaseTransformer :: from_pretrained"]
        LL["llama.py :: NaiveTransformer / DualARTransformer"]
        LR["lora.py :: setup_lora"]
    end

    PB -->|Read by read_pb_stream| DS
    DS -->|Wrapped in| DM
    DM -->|Injected into| TM
    TM -->|Instantiates| LM
    LM -->|Wraps| LL
    BT -->|Initializes| LL
    LR -->|Modifies| LL
    LM -->|Monitored by| CB
```

Sources: [fish_speech/datasets/semantic.py:59-113](), [fish_speech/configs/text2semantic_finetune.yaml:58-65](), [fish_speech/datasets/semantic.py:23-24](), [fish_speech/train.py:54-71]()

## Configuration Structure

The training configuration uses Hydra's hierarchical system. The primary entry point for fine-tuning is `fish_speech/configs/text2semantic_finetune.yaml`, which inherits from `fish_speech/configs/base.yaml` [fish_speech/configs/text2semantic_finetune.yaml:1-3]().

### Core Training Parameters
| Parameter | Default Value | File:Line |
|-----------|---------------|-----------|
| `accumulate_grad_batches` | `1` | [fish_speech/configs/text2semantic_finetune.yaml:11]() |
| `precision` | `bf16-true` | [fish_speech/configs/text2semantic_finetune.yaml:15]() |
| `val_check_interval` | `100` | [fish_speech/configs/text2semantic_finetune.yaml:17]() |
| `gradient_clip_val` | `1.0` | [fish_speech/configs/text2semantic_finetune.yaml:12]() |
| `max_steps` | `10000` | [fish_speech/configs/text2semantic_finetune.yaml:14]() |

### Optimizer and Scheduler
The system uses `AdamW` with a learning rate of `1e-4` and specific beta values `[0.9, 0.95]` [fish_speech/configs/text2semantic_finetune.yaml:67-73](). The learning rate follows a constant schedule with a linear warmup phase defined in `fish_speech/scheduler.py` [fish_speech/scheduler.py:28-41](). Weight decay is applied selectively, excluding biases, normalization weights, and embeddings [fish_speech/models/text2semantic/lit_module.py:44-50]().

Sources: [fish_speech/configs/text2semantic_finetune.yaml:67-82](), [fish_speech/scheduler.py:28-41](), [fish_speech/models/text2semantic/lit_module.py:43-73]()

## LoRA Fine-tuning

LoRA (Low-Rank Adaptation) is supported for both the "Slow" (semantic) and "Fast" (acoustic) layers of the Dual-AR architecture. This is managed by the `loralib` integration in `fish_speech/models/text2semantic/lora.py` [fish_speech/models/text2semantic/lora.py:3-4]().

### LoRA Implementation Detail
The `setup_lora` function replaces standard `nn.Linear` and `nn.Embedding` layers with their LoRA counterparts. It supports targeting specific modules using prefixes:
- `attention`, `mlp`, `embeddings`, `output`: Targets the Slow AR transformer [fish_speech/models/text2semantic/lora.py:37-40]().
- `fast_attention`, `fast_mlp`, `fast_embeddings`, `fast_output`: Targets the Fast AR transformer [fish_speech/models/text2semantic/lora.py:43-46]().

```mermaid
graph LR
    subgraph "lora.py :: setup_lora"
        A["Identify Target Modules"] --> B["Replace nn.Linear with lora.Linear"]
        B --> C["Replace nn.Embedding with lora.Embedding"]
        C --> D["mark_only_lora_as_trainable"]
    end
    subgraph "merge_lora.py :: merge"
        E["Load Base Weight"] --> F["Load LoRA State Dict"]
        F --> G["Merge and Save Weights"]
    end
    D -.-> E
```

### Merging Weights
After training, LoRA weights must be merged back into the base model for optimized inference using `tools/llama/merge_lora.py` [tools/llama/merge_lora.py:16-21](). The script performs a strict validation to ensure the merged model is mathematically different from the base model, confirming the LoRA weights were correctly applied [tools/llama/merge_lora.py:80-92]().

Sources: [fish_speech/models/text2semantic/lora.py:32-105](), [fish_speech/configs/lora/r_32_alpha_16_fast.yaml:1-10](), [tools/llama/merge_lora.py:16-75]()

## Data Pipeline and Preparation

Training data is consumed via `AutoTextSemanticInstructionIterableDataset` [fish_speech/datasets/semantic.py:59]().

### Dataset Preparation Workflow
1.  **Normalization**: Loudness normalization using `fish-audio-preprocess` [docs/en/finetune.md:31-35]().
2.  **VQ Extraction**: Extracting semantic tokens from audio using `tools/vqgan/extract_vq.py`. This generates `.npy` files containing the codebook indices [docs/en/finetune.md:49-58]().
3.  **Protobuf Packing**: Packing audio tokens and `.lab` transcriptions into protocol buffer shards using `tools/llama/build_dataset.py` [docs/en/finetune.md:81-88]().

### Data Loading Flow
- **Sharding**: Splitting protocol buffer files across DDP ranks and worker threads using `split_by_rank_worker` [fish_speech/datasets/semantic.py:32-56]().
- **Augmentation**: Randomly concatenating sentences from the same speaker to form longer sequences [fish_speech/datasets/semantic.py:63]().
- **Interactive Mode**: Using `interactive_prob` (default 0.7) to decide between single-turn and multi-turn formats [fish_speech/configs/text2semantic_finetune.yaml:36]().

Sources: [docs/en/finetune.md:31-88](), [fish_speech/datasets/semantic.py:32-56](), [fish_speech/datasets/semantic.py:118-183](), [fish_speech/configs/text2semantic_finetune.yaml:28-47]()

## Checkpoint Management

Checkpoints are managed by the `ModelCheckpoint` callback.
- **Frequency**: Saved every `every_n_train_steps`, which is linked to the validation interval `val_check_interval` [fish_speech/configs/text2semantic_finetune.yaml:85-87]().
- **Selective Saving**: When using LoRA, the `on_save_checkpoint` hook in `TextToSemantic` ensures only the LoRA parameters are stored in the checkpoint to save space [fish_speech/models/text2semantic/lit_module.py:32-42]().
- **Auto-Resume**: The training script automatically detects and resumes from the latest checkpoint in the project directory if available [fish_speech/train.py:92-95]().

Sources: [fish_speech/configs/text2semantic_finetune.yaml:84-87](), [fish_speech/models/text2semantic/lit_module.py:32-42](), [fish_speech/train.py:89-110]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .pre-commit-config.yaml
- fish_speech/datasets/concat_repeat.py
- fish_speech/datasets/protos/text-data.proto
- fish_speech/datasets/protos/text_data_pb2.py
- fish_speech/datasets/protos/text_data_stream.py
- fish_speech/utils/file.py
- fish_speech/utils/rich_utils.py
- tools/llama/build_dataset.py
- tools/vqgan/create_train_split.py
- tools/vqgan/extract_vq.py

</details>



This page covers the data preparation pipeline for training Fish-Speech models, including audio file organization, VQ feature extraction, text cleaning, and protobuf dataset packing. The process converts raw audio and transcriptions into a structured format optimized for the Dual-AR transformer architecture.

## Overview of Data Workflow

The data preparation pipeline consists of three main stages:
1.  **Audio Processing**: Extracting semantic VQ tokens from raw audio.
2.  **Text Processing**: Cleaning and normalizing transcriptions.
3.  **Dataset Packing**: Combining tokens and text into sharded Protobuf (`.protos`) files.

### Data Flow Diagram

The following diagram bridges the natural language data to the code entities responsible for processing them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Audio (.wav, .mp3)"]
        B["Transcriptions (.lab, .txt)"]
    end

    subgraph "Code Entity Space: tools/vqgan/extract_vq.py"
        C["torchaudio.load()"]
        D["DAC.encode()"]
        E["numpy.save(.npy)"]
    end

    subgraph "Code Entity Space: tools/llama/build_dataset.py"
        F["re.sub() cleaning"]
        G["TextData (Protobuf)"]
        H["pack_pb_stream()"]
        I["Sharded .protos Files"]
    end

    A --> C
    C --> D
    D --> E
    B --> F
    E --> G
    F --> G
    G --> H
    H --> I
```

**Sources:** [tools/vqgan/extract_vq.py:1-25](), [tools/llama/build_dataset.py:1-20](), [tools/llama/build_dataset.py:79-83]()

---

## 1. VQ Feature Extraction

The `extract_vq.py` script converts audio waveforms into discrete semantic tokens using a Vector Quantized (VQ) GAN or DAC model. These tokens represent the "acoustic" half of the training data.

### Process Flow
1.  **Model Loading**: The script initializes a model (default `modded_dac_vq`) via Hydra configuration and loads the checkpoint [tools/vqgan/extract_vq.py:58-87]().
2.  **Audio Normalization**: Audio is resampled to the model's required sample rate using `torchaudio.functional.resample` [tools/vqgan/extract_vq.py:108-108]().
3.  **Batch Encoding**: Files are processed in batches using `model.encode` to generate indices [tools/vqgan/extract_vq.py:126-126]().
4.  **Persistence**: Extracted indices are saved as `.npy` files alongside the original audio [tools/vqgan/extract_vq.py:137-138]().

```mermaid
flowchart LR
    subgraph "extract_vq.py: process_batch()"
        Load["torchaudio.load()"]
        Resample["torchaudio.functional.resample()"]
        Pad["torch.nn.functional.pad()"]
        Encode["model.encode()"]
        Save["np.save(.npy)"]
    end

    Audio --> Load --> Resample --> Pad --> Encode --> Save
```

**Sources:** [tools/vqgan/extract_vq.py:89-140](), [tools/vqgan/extract_vq.py:57-87]()

### Multi-GPU/Worker Support
The script supports parallel extraction by spawning multiple workers. It uses `SLURM_PROCID` and `SLURM_NTASKS` (or manual spawning) to partition the file list based on `RANK` and `WORLD_SIZE` [tools/vqgan/extract_vq.py:43-44](), [tools/vqgan/extract_vq.py:161-194]().

---

## 2. Text Cleaning and Normalization

Text cleaning is performed during the dataset building phase to ensure consistency. The `run_task` function in `build_dataset.py` handles basic normalization using regular expressions.

| Feature | Implementation |
| :--- | :--- |
| **Bracket Removal** | Replaces `{ xxx }` and `< xxx >` with spaces [tools/llama/build_dataset.py:80-81](). |
| **Whitespace Normalization** | Collapses multiple spaces into a single space [tools/llama/build_dataset.py:82-82](). |
| **Encoding** | Reads text files using `utf-8` encoding [tools/llama/build_dataset.py:34-37](). |

**Sources:** [tools/llama/build_dataset.py:78-83]()

---

## 3. Dataset Packing (Protobuf)

The `build_dataset.py` script aggregates `.npy` VQ features and corresponding text into a highly efficient Protobuf-based stream format.

### Data Structures
The system uses Google Protocol Buffers to define the data schema. These are defined in `text-data.proto` and compiled into `text_data_pb2.py`.

*   **`Semantics`**: Wraps the sequence of VQ token integers (repeated uint32) [fish_speech/datasets/protos/text_data_pb2.py:18-18](), [fish_speech/datasets/protos/text-data.proto:5-7]().
*   **`Sentence`**: Combines a list of strings (`texts`) with their corresponding `Semantics` [fish_speech/datasets/protos/text_data_pb2.py:18-18](), [fish_speech/datasets/protos/text-data.proto:9-12]().
*   **`TextData`**: The top-level container including `source`, `name` (speaker), and a list of `Sentence` objects [fish_speech/datasets/protos/text_data_pb2.py:18-18](), [fish_speech/datasets/protos/text-data.proto:14-18]().

**Sources:** [fish_speech/datasets/protos/text_data_pb2.py:1-35](), [fish_speech/datasets/protos/text-data.proto:1-25]()

### Packing Logic (`build_dataset.py`)
1.  **Task Generation**: Scans directories for pairs of `.npy` and text files via `task_generator_folder` [tools/llama/build_dataset.py:23-53]() or uses a filelist via `task_generator_filelist` [tools/llama/build_dataset.py:55-63]().
2.  **Grouping**: Files are grouped by speaker (the parent folder name) [tools/llama/build_dataset.py:30-44]().
3.  **Parallel Execution**: A `multiprocessing.Pool` runs `run_task` to clean text, load `.npy` semantics, and pack them into a Protobuf stream [tools/llama/build_dataset.py:65-108](), [tools/llama/build_dataset.py:147-148]().
4.  **Sharding**: To prevent massive file sizes, the script writes to sharded `.protos` files based on `shard_size` (default 10MB) [tools/llama/build_dataset.py:125-126](), [tools/llama/build_dataset.py:155-160]().

```mermaid
flowchart TD
    subgraph "build_dataset.py: main()"
        Input["--input (folder/filelist)"]
        Gen["task_generator_folder()"]
        Pool["multiprocessing.Pool"]
        Pack["run_task()"]
        Shard["Shard Manager"]
        Output["00000000.protos"]
    end

    Input --> Gen --> Pool --> Pack --> Shard --> Output
```

**Sources:** [tools/llama/build_dataset.py:23-53](), [tools/llama/build_dataset.py:65-108](), [tools/llama/build_dataset.py:147-160]()

---

## 4. Train/Val Splitting

The `create_train_split.py` script provides utilities to filter and split filelists for training.

*   **Duration Filtering**: Uses `pydub.AudioSegment` to exclude audio based on `min-duration` and `max-duration` [tools/vqgan/create_train_split.py:30-45]().
*   **Split Calculation**: Supports `val-ratio` or a fixed `val-count`. If neither is specified, it defaults to `min(100, 20%)` of the files [tools/vqgan/create_train_split.py:57-69]().
*   **Output**: Generates `vq_train_filelist.txt` and `vq_val_filelist.txt` in the root directory [tools/vqgan/create_train_split.py:73-77]().

**Sources:** [tools/vqgan/create_train_split.py:13-80]()

---

## 5. Dataset Utilities

### ConcatRepeatDataset
The `ConcatRepeatDataset` class allows combining multiple datasets while repeating them a specific number of times. This is useful for balancing datasets of different sizes during training [fish_speech/datasets/concat_repeat.py:8-22](). It uses `bisect_right` on `cumulative_sizes` to efficiently map global indices to specific dataset samples [fish_speech/datasets/concat_repeat.py:38-53]().

### File Management Utilities
The module `fish_speech/utils/file.py` serves as the backbone for file I/O across the preparation tools.
*   **Supported Formats**: Filters for standard audio extensions like `.mp3, .wav, .flac, .ogg, .m4a` [fish_speech/utils/file.py:8-19]().
*   **Filelist Loading**: The `load_filelist` function supports a pipe-separated format: `path|speaker|language|text` [fish_speech/utils/file.py:106-111](). It maps language codes (e.g., `ja` to `jp`) and validates file existence [fish_speech/utils/file.py:115-129]().

**Sources:** [fish_speech/datasets/concat_repeat.py:8-54](), [fish_speech/utils/file.py:8-139]()

---

## 6. Pre-commit Quality Control

The project uses `pre-commit` hooks to maintain data and code quality:
*   **isort & black**: Ensures consistent Python formatting [ .pre-commit-config.yaml:5-14]().
*   **YAML/JSON Checkers**: Validates configuration and data files [ .pre-commit-config.yaml:20-21]().
*   **Large File Prevention**: Blocks files larger than 5MB from being accidentally committed [ .pre-commit-config.yaml:24-25]().

**Sources:** [.pre-commit-config.yaml:1-26]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fish_speech/inference_engine/reference_loader.py
- fish_speech/text/__init__.py
- tools/api_server.py
- tools/llama/quantize.py
- tools/run_webui.py
- tools/server/model_manager.py
- tools/server/model_utils.py
- tools/server/views.py

</details>



Fish Audio S2 provides four distinct user interfaces for interacting with the TTS system: **Command Line Tools** for scripting and automation, a **Gradio Web UI** for interactive experimentation, a modern **React-based Web UI** for a production-grade frontend experience, and a **REST API Server** for integration. Each interface is designed for different use cases but shares the same underlying inference engine and model management infrastructure.

For detailed information about each interface, see:
- Command-line usage and scripts: [Command Line Tools](#5.1)
- Interactive web interfaces: [Web UI (Gradio and React)](#5.2)  
- Production REST API: [API Server](#5.3)

## Interface Overview

Fish Audio S2 offers multiple ways to generate speech and manage models:

| Interface | Primary Use Case | Technology | Port/Access | Streaming |
|-----------|-----------------|------------|-------------|-----------|
| **CLI Tools** | Batch processing, development | Python Scripts | Direct | No |
| **Gradio WebUI** | Rapid testing, local usage | Gradio (Python) | 7860 | No |
| **React WebUI** | Production frontend, modern UX | React/TS/Vite | 8080 (`/ui`) | Yes |
| **REST API** | Integration, deployment | Kui (ASGI) | 8080 | Yes |

### Command Line Interface
Direct Python scripts for running inference, preprocessing data, and managing models. Key tools include `tools/llama/generate.py` for semantic token generation and `tools/llama/quantize.py` for model optimization via `WeightOnlyInt8QuantHandler` [tools/llama/quantize.py:190-209](). Best for automated workflows and batch processing.

### Web UI (Gradio)
The legacy browser-based interface built with Gradio, launched via `tools/run_webui.py`. It initializes a `TTSInferenceEngine` [tools/run_webui.py:77-82]() and provides interactive controls for model selection and reference audio upload. It supports `cuda`, `mps`, `xpu`, and `cpu` backends [tools/run_webui.py:48-57]().

### Awesome Web UI (React)
A modern, high-performance web interface located in `awesome_webui/`. It is served by the API server at the `/ui` endpoint [tools/server/views.py:61-72](). If the built static files exist at `awesome_webui/dist/index.html`, the server provides the production frontend directly [tools/server/views.py:67-68]().

### REST API Server
Production-ready HTTP server built with Kui at `tools/api_server.py`. Exposes RESTful endpoints for TTS generation, VQGAN encoding/decoding, and reference voice management [tools/server/views.py:57-188](). It uses `uvicorn` as the ASGI server and supports multi-worker configurations [tools/api_server.py:138-145]().

## Architecture

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["CLI Tools<br/>(generate.py, quantize.py)"]
        Gradio["Gradio WebUI<br/>tools/run_webui.py"]
        ReactUI["Awesome WebUI<br/>awesome_webui/ (React)"]
        APIServer["API Server<br/>tools/api_server.py"]
    end
    
    subgraph "Shared Infrastructure"
        ModelMgr["ModelManager<br/>tools/server/model_manager.py"]
        Engine["TTSInferenceEngine<br/>fish_speech/inference_engine/"]
        RefLoader["ReferenceLoader<br/>reference_loader.py"]
    end
    
    subgraph "Core Models"
        Llama["Llama Model<br/>(launch_thread_safe_queue)"]
        Decoder["DAC/VQGAN Decoder<br/>(load_decoder_model)"]
    end
    
    subgraph "Storage"
        Checkpoints[("checkpoints/")]
        References[("references/")]
    end
    
    CLI -.direct.-> Llama
    Gradio --> Engine
    ReactUI --> APIServer
    APIServer --> ModelMgr
    
    ModelMgr --> Engine
    Engine --> RefLoader
    Engine --> Llama
    Engine --> Decoder
    
    RefLoader --> References
    ModelMgr --> Checkpoints
```

**Sources**: [tools/api_server.py:87-97](), [tools/run_webui.py:77-82](), [tools/server/model_manager.py:11-54](), [tools/server/views.py:61-72](), [tools/run_webui.py:60-72]()

## Shared Components

### ModelManager
The `ModelManager` class [tools/server/model_manager.py:11-21]() centralizes model lifecycle management for the API. It is used to handle:
- **Model Loading**: Initializes the `llama_queue` via `launch_thread_safe_queue` and the `decoder_model` [tools/server/model_manager.py:56-78]().
- **Device Management**: Automatically detects and handles placement on `cuda`, `mps`, or `cpu` [tools/server/model_manager.py:31-37]().
- **Warm-up**: Performs a dry-run inference using `ServeTTSRequest` to avoid first-time latency [tools/server/model_manager.py:80-93]().

### TTSInferenceEngine
The `TTSInferenceEngine` orchestrates the complete pipeline. In the API server, it is accessed via `app.state.model_manager.tts_inference_engine` [tools/server/views.py:153-155](). It coordinates:
1. **Reference Loading**: Managed via the `ReferenceLoader` component [fish_speech/inference_engine/reference_loader.py:23-29]().
2. **Generation**: Producing audio from text and references, supporting both synchronous and asynchronous inference [tools/server/views.py:173-197]().

### ReferenceLoader
Manages voice cloning references [fish_speech/inference_engine/reference_loader.py:23-31]():
- **Caching**: Uses `ref_by_id` and `ref_by_hash` (SHA256) to avoid redundant VQ encoding [fish_speech/inference_engine/reference_loader.py:29-30, 105-120]().
- **Persistence**: Saves new references to the `references/` directory, requiring both an audio file and a `.lab` text file [fish_speech/inference_engine/reference_loader.py:70-71, 180-184]().
- **Audio Processing**: Handles resampling and mono-conversion via `torchaudio` [fish_speech/inference_engine/reference_loader.py:141-153]().

**Sources**: [tools/server/model_manager.py:11-54](), [fish_speech/inference_engine/reference_loader.py:23-131](), [tools/server/views.py:153-155](), [tools/server/model_utils.py:51-56]()

## API Request/Response Flow

The API server uses Pydantic schemas for validation and supports efficient binary protocols.

```mermaid
sequenceDiagram
    participant Client as Web Browser / Script
    participant API as API Server (tools/api_server.py)
    participant View as views.py (tts route)
    participant Engine as TTSInferenceEngine
    
    Client->>API: POST /v1/tts (ServeTTSRequest)
    API->>View: Invoke tts()
    View->>Engine: inference_async(req, engine)
    Engine-->>View: yield audio chunks
    View-->>API: StreamResponse (audio/wav)
    API-->>Client: Binary stream
```

**Sources**: [tools/server/views.py:146-181](), [tools/server/api_utils.py:39-44](), [tools/api_server.py:69-77]()

### Request Schema
The `ServeTTSRequest` includes:
- `text`: Input text for synthesis [tools/server/views.py:159]().
- `references`: List of `ServeReferenceAudio` objects.
- `streaming`: Boolean to enable chunked delivery via `StreamResponse` [tools/server/views.py:173-180]().
- `format`: Output format, where streaming specifically requires `wav` [tools/server/views.py:166-170]().

### Serialization
The server handles multiple content types via `MsgPackRequest` [tools/api_server.py:75]():
- `application/msgpack`: High-performance binary serialization using `ormsgpack` [tools/server/views.py:104-107, 135-138]().
- `application/json`: Standard JSON for web compatibility.

**Sources**: [tools/server/views.py:146-197](), [tools/api_server.py:68-77](), [tools/server/api_utils.py:27]()

## API Endpoints

The server exposes endpoints for full TTS and Codec control [tools/server/views.py:58-206]():

| Category | Endpoint | Method | Description |
|----------|----------|--------|-------------|
| **Core** | `/v1/tts` | POST | Text-to-speech generation [tools/server/views.py:146]() |
| **Codec** | `/v1/vqgan/encode` | POST | Audio to VQ tokens via `cached_vqgan_batch_encode` [tools/server/views.py:86-98]() |
| **Codec** | `/v1/vqgan/decode` | POST | VQ tokens to audio via `batch_vqgan_decode` [tools/server/views.py:115-128]() |
| **Refs** | `/v1/references/add` | POST | Add a reference voice (ID, audio, text) [tools/server/views.py:208-211]() |
| **System** | `/v1/health` | GET/POST | Service health check [tools/server/views.py:75-83]() |
| **UI** | `/ui` | GET | Serves the React-based Awesome WebUI [tools/server/views.py:61-72]() |

**Sources**: [tools/server/views.py:58-211](), [tools/server/model_utils.py:55-86]()

## Authentication
The API server includes a `bearer_auth` middleware [tools/api_server.py:39-56]():
- If `api_key` is configured in `args`, the `verify` function checks the `Authorization` header [tools/api_server.py:40-43, 48-49]().
- Requests failing authentication raise an `HTTPException` with status 401 [tools/api_server.py:42]().

**Sources**: [tools/api_server.py:35-56]()

---

# Page: Command Line Tools

# Command Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/en/inference.md
- docs/en/server.md
- docs/zh/inference.md
- tools/api_client.py
- tools/llama/quantize.py
- tools/run_webui.py
- tools/server/model_manager.py

</details>



This document covers the command line interface (CLI) tools for the Fish Speech TTS system, providing direct programmatic access to the text-to-speech pipeline. These tools enable batch processing, scripting, and integration into automated workflows without requiring a web interface or API server.

For interactive usage, see [Web UI (Gradio and React)](#5.2). For server-based deployments, see [API Server](#5.3). For comprehensive inference guidance including all interface options, see [Running Inference](#4.1).

## Overview

The Fish Speech command line tools implement a three-stage inference pipeline that mirrors the core TTS architecture. The CLI provides direct access to the underlying models and is optimized for batch processing and automated deployment scenarios.

Title: CLI Inference Data Flow
```mermaid
graph TD
    Input["Input Text + Optional Reference Audio"] --> Stage1["Stage 1: VQ Token Extraction"]
    Stage1 --> Stage2["Stage 2: Text-to-Semantic Generation"] 
    Stage2 --> Stage3["Stage 3: Audio Generation"]
    Stage3 --> Output["Output Audio Files"]
    
    Stage1 --> dac_inference["fish_speech/models/dac/inference.py<br/>--checkpoint-path codec.pth"]
    Stage2 --> t2s_inference["fish_speech/models/text2semantic/inference.py<br/>--text --prompt-text --prompt-tokens"]
    Stage3 --> dac_inference2["fish_speech/models/dac/inference.py<br/>-i codes_N.npy"]
    
    dac_inference --> fake_npy["fake.npy"]
    dac_inference --> fake_wav["fake.wav"] 
    t2s_inference --> codes_files["codes_N.npy"]
    dac_inference2 --> final_audio["Final Audio Output"]
```

Sources: [docs/en/inference.md:18-55](), [fish_speech/models/text2semantic/inference.py:1-40]()

## Stage 1: VQ Token Extraction

The first stage extracts Vector Quantized (VQ) tokens from reference audio using the DAC codec model. This stage is mandatory for voice cloning to generate the prompt tokens required by the semantic model.

### Basic Usage

```bash
python fish_speech/models/dac/inference.py \
    -i "test.wav" \
    --checkpoint-path "checkpoints/s2-pro/codec.pth"
```

### Parameters

| Parameter | Description | Default | Required |
|-----------|-------------|---------|----------|
| `-i, --input` | Input audio file path | - | Yes |
| `--checkpoint-path` | Path to codec checkpoint | `checkpoints/s2-pro/codec.pth` | Yes |
| `--device` | Computing device | `cuda` | No |

### Output Files

- `fake.npy`: VQ token codes for the reference audio, used as `--prompt-tokens` in Stage 2. [docs/en/inference.md:25-26]()
- `fake.wav`: Reconstructed audio for verification. [docs/en/inference.md:25-26]()

Sources: [docs/en/inference.md:18-26](), [tools/run_webui.py:30-33]()

## Stage 2: Text-to-Semantic Generation

The second stage converts input text to semantic tokens using the LLaMA-based transformer. This script handles the prompt engineering required to condition the model on reference audio tokens.

### Basic Usage

```bash
python fish_speech/models/text2semantic/inference.py \
    --text "The text you want to convert" \
    --prompt-text "Your reference text" \
    --prompt-tokens "fake.npy" \
    --compile
```

### Parameters

| Parameter | Description | Default | Required |
|-----------|-------------|---------|----------|
| `--text` | Input text for synthesis | - | Yes |
| `--prompt-text` | Reference text for voice cloning | - | No |
| `--prompt-tokens` | VQ tokens from Stage 1 (`.npy`) | - | No |
| `--compile` | Enable `torch.compile` optimization | False | No |
| `--half` | Use fp16 for non-bf16 GPUs | False | No |

### Performance Optimization

The `--compile` flag enables CUDA kernel fusion for faster inference. For production environments, the system also supports integration with `sglang` for further acceleration. [docs/en/inference.md:40-42]()

### Output Files

Creates `codes_N.npy` files (where N is an integer starting from 0) containing the generated semantic tokens. [docs/en/inference.md:37-38]()

Sources: [docs/en/inference.md:28-46](), [fish_speech/models/text2semantic/inference.py:184-222]()

## Stage 3: Audio Generation

The final stage converts the generated semantic tokens (`codes_N.npy`) back to audible speech using the DAC decoder.

### Basic Usage

```bash
python fish_speech/models/dac/inference.py \
    -i "codes_0.npy"
```

Sources: [docs/en/inference.md:47-55]()

## Model Quantization and API Tools

### Quantization Tool

The `tools/llama/quantize.py` script allows for model weight compression. It primarily implements weight-only int8 per-channel quantization via the `WeightOnlyInt8QuantHandler` class to reduce VRAM requirements. [tools/llama/quantize.py:190-209]()

```bash
python tools/llama/quantize.py \
    --checkpoint-path "checkpoints/s2-pro" \
    --mode "int8"
```

### API Client CLI

The `tools/api_client.py` provides a programmatic CLI for interacting with a running `api_server.py`. It supports features like streaming audio playback and complex request construction including multiple reference audios. [tools/api_client.py:16-137]()

```bash
python tools/api_client.py \
  --url http://127.0.0.1:8080/v1/tts \
  --text "Hello from Fish Speech" \
  --reference_id my-speaker \
  --streaming
```

Title: Model Management and Inference Architecture
```mermaid
graph TB
    CLI_Entry["tools/run_webui.py / tools/api_server.py"] --> Mgr["ModelManager"]
    Mgr --> LlamaQ["launch_thread_safe_queue"]
    Mgr --> DecLoad["load_decoder_model"]
    
    LlamaQ --> InfEngine["TTSInferenceEngine"]
    DecLoad --> InfEngine
    
    subgraph "fish_speech/inference_engine.py"
        InfEngine --> Inference["inference(ServeTTSRequest)"]
    end

    subgraph "tools/server/model_manager.py"
        Mgr --> Warmup["warm_up()"]
    end
```

Sources: [tools/run_webui.py:59-82](), [tools/server/model_manager.py:11-54](), [tools/api_client.py:161-182]()

## Technical Implementation Details

### Model Management
The `ModelManager` class in `tools/server/model_manager.py` centralizes the loading of both the LLaMA semantic model and the DAC decoder. It handles device selection (CUDA, MPS, XPU, or CPU) and precision settings. [tools/server/model_manager.py:11-44]()

### Thread-Safe Inference
To handle concurrent requests in server or multi-threaded UI environments, the LLaMA model is typically wrapped in a queue via `launch_thread_safe_queue`. This ensures that the KV cache and model state are accessed sequentially. [tools/run_webui.py:60-65](), [tools/server/model_manager.py:61-66]()

### API Request Schema
CLI tools like `api_client.py` use the `ServeTTSRequest` Pydantic model to validate parameters before sending them to the server. This schema includes parameters for sampling (`top_p`, `temperature`), repetition control (`repetition_penalty`), and output formatting. [tools/api_client.py:161-182](), [tools/run_webui.py:87-97]()

Sources: [tools/server/model_manager.py:11-94](), [tools/api_client.py:87-107](), [tools/run_webui.py:44-82]()

---

# Page: Web UI (Gradio and React)

# Web UI (Gradio and React)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- awesome_webui/package.json
- awesome_webui/src/App.tsx
- fish_speech/i18n/locale/en_US.json
- fish_speech/i18n/locale/es_ES.json
- fish_speech/i18n/locale/ja_JP.json
- fish_speech/i18n/locale/pt_BR.json
- fish_speech/i18n/locale/zh_CN.json
- tools/llama/quantize.py
- tools/run_webui.py
- tools/server/model_manager.py

</details>



Fish Speech provides two distinct web interfaces: a legacy **Gradio-based WebUI** for rapid prototyping and local use, and a modern **Awesome WebUI** built with React, TypeScript, and Vite for a high-performance, streaming-capable user experience.

## 1. Legacy Gradio WebUI (`run_webui.py`)

The Gradio interface serves as the primary tool for researchers and local users to interact with the model. It encapsulates model management, inference processing, and UI components into a single Python process.

### Architecture and Data Flow

The Gradio Web UI follows a modular architecture that separates the core `TTSInferenceEngine` from the interface definition. It utilizes `launch_thread_safe_queue` to handle concurrent requests to the Llama model [tools/run_webui.py:60-65]().

**Code Entity Mapping: Gradio Pipeline**

```mermaid
graph TB
    subgraph EntryPoint["Entry Point (tools/run_webui.py)"]
        RunWebUIScript["run_webui.py<br/>Main Script"]
        ArgParser["parse_args()<br/>CLI Configuration"]
    end
    
    subgraph ModelMgmt["Model Management"]
        LlamaQueue["launch_thread_safe_queue()<br/>Text-to-Semantic Model"]
        DecoderModel["load_decoder_model()<br/>DAC Codec"]
        TTSInferenceEngine["TTSInferenceEngine<br/>Core Pipeline"]
    end
    
    subgraph GradioInterface["Gradio Interface (tools/webui)"]
        BuildApp["build_app()<br/>UI Factory"]
        InferenceWrapper["get_inference_wrapper()<br/>Callback Function"]
        GradioBlocks["gr.Blocks<br/>UI Framework"]
    end
    
    subgraph UserComponents["User Components"]
        TextInput["gr.Textbox<br/>Input Text"]
        RefAudio["gr.Audio<br/>Reference Audio"]
        GenerateBtn["gr.Button<br/>Generate"]
        AudioOutput["gr.Audio<br/>Generated Speech"]
    end
    
    RunWebUIScript --> ArgParser
    ArgParser --> LlamaQueue
    ArgParser --> DecoderModel
    LlamaQueue --> TTSInferenceEngine
    DecoderModel --> TTSInferenceEngine
    TTSInferenceEngine --> InferenceWrapper
    InferenceWrapper --> BuildApp
    BuildApp --> GradioBlocks
    GradioBlocks --> TextInput
    GradioBlocks --> RefAudio
    GradioBlocks --> GenerateBtn
    GradioBlocks --> AudioOutput
```

**Sources:** [tools/run_webui.py:22-41](), [tools/run_webui.py:60-82](), [tools/run_webui.py:104-106]()

### Model Management and Initialization

The script initializes hardware acceleration by checking for MPS, XPU, or CUDA availability [tools/run_webui.py:48-57](). It then loads the `TTSInferenceEngine`, which orchestrates the Llama semantic queue and the VQ-GAN decoder [tools/run_webui.py:77-82](). A dry run is performed upon launch to warm up the model and reduce first-time latency [tools/run_webui.py:85-99]().

**Sources:** [tools/run_webui.py:48-99](), [tools/server/model_manager.py:11-55]()

### Internationalization (i18n)

The Gradio interface supports multiple languages through JSON locale files. These files map UI strings to localized versions, covering languages such as Chinese, Japanese, Spanish, and Portuguese.

| Language | Locale File | Sample Key |
|----------|-------------|------------|
| **English** | [fish_speech/i18n/locale/en_US.json]() | `"Input Text": "Input Text"` |
| **Chinese** | [fish_speech/i18n/locale/zh_CN.json]() | `"Input Text": "输入文本"` |
| **Japanese** | [fish_speech/i18n/locale/ja_JP.json]() | `"Input Text": "入力テキスト"` |
| **Spanish** | [fish_speech/i18n/locale/es_ES.json]() | `"Input Text": "Texto de Entrada"` |
| **Portuguese** | [fish_speech/i18n/locale/pt_BR.json]() | `"Input Text": "Texto de Entrada"` |

**Sources:** [fish_speech/i18n/locale/en_US.json:37](), [fish_speech/i18n/locale/zh_CN.json:37](), [fish_speech/i18n/locale/ja_JP.json:37](), [fish_speech/i18n/locale/es_ES.json:37](), [fish_speech/i18n/locale/pt_BR.json:43]()

---

## 2. Awesome WebUI (`awesome_webui/`)

The "Awesome WebUI" is a modern frontend built with **React 19**, **TypeScript**, and **Vite**. It is designed for production environments, offering features like streaming audio playback via `MediaSource` and a more responsive state management system.

### Tech Stack and Dependencies
The project uses a standard modern frontend stack:
- **Framework**: React 19 [awesome_webui/package.json:26]()
- **Styling**: Tailwind CSS 4 and Radix UI [awesome_webui/package.json:29](), [awesome_webui/package.json:13-21]()
- **Icons**: Lucide React [awesome_webui/package.json:25]()
- **Build Tool**: Vite [awesome_webui/package.json:43]()

### Key State and Data Structures
The React application manages complex TTS states including speaker groups and reference audio buffers.

```typescript
// From awesome_webui/src/App.tsx
type ControlsState = {
  chunkLength: number;
  maxNewTokens: number;
  temperature: number;
  topP: number;
  repetitionPenalty: number;
  normalize: boolean;
  format: AudioFormat; // 'mp3' | 'wav' | 'pcm' | 'opus'
  latency: LatencyMode; // 'normal' | 'balanced'
}

type ReferenceItem = {
  id: number;
  name: string;
  audio: ArrayBuffer;
  text: string;
  previewUrl: string;
}

type SpeakerGroup = {
  id: number;
  references: ReferenceItem[];
}
```

**Sources:** [awesome_webui/src/App.tsx:54-87]()

### Data Flow: From UI to API
The Awesome WebUI communicates with the API server by constructing JSON payloads. It handles binary audio data by converting `ArrayBuffer` to Base64 strings via `arrayBufferToBase64` [awesome_webui/src/App.tsx:120-127]().

**Code Entity Mapping: React Frontend to API**

```mermaid
graph LR
    subgraph ReactApp["React Application (App.tsx)"]
        UIState["ControlsState + SpeakerGroups"]
        PayloadBuilder["buildRequestPayload()"]
        StreamHandler["MediaSource / SourceBuffer"]
    end

    subgraph APIServer["API Server (tools/server)"]
        ModelManager["ModelManager"]
        TTSHandler["/v1/tts"]
    end

    UIState --> PayloadBuilder
    PayloadBuilder -- "JSON + Base64 Audio" --> TTSHandler
    TTSHandler -- "Streaming Response" --> StreamHandler
    TTSHandler --> ModelManager
```

**Sources:** [awesome_webui/src/App.tsx:171-188](), [awesome_webui/src/App.tsx:214-217](), [tools/server/model_manager.py:11-55]()

### Key Functions in `App.tsx`
- `buildRequestPayload`: Aggregates text, controls, and reference audio into the `ServeTTSRequest` format expected by the backend [awesome_webui/src/App.tsx:171-188]().
- `canUseStreamingPlayback`: Checks browser support for `MediaSource` for the selected audio format [awesome_webui/src/App.tsx:214-217]().
- `arrayBufferToBase64`: Utility to prepare binary audio files for JSON transmission [awesome_webui/src/App.tsx:120-127]().
- `createSpeakerGroup`: Initializes a new speaker group with a unique ID [awesome_webui/src/App.tsx:129-134]().

---

## 3. Comparison and Launching

### Launching the Gradio WebUI
Use the provided runner script to load specific checkpoints. The script automatically detects hardware acceleration (CUDA, MPS, XPU, or CPU) [tools/run_webui.py:48-57]().
```bash
python tools/run_webui.py \
    --llama-checkpoint-path checkpoints/s2-pro \
    --decoder-checkpoint-path checkpoints/s2-pro/codec.pth \
    --compile
```
**Sources:** [tools/run_webui.py:22-41](), [tools/run_webui.py:48-58]()

### Launching the Awesome WebUI (Development)
The React frontend requires Node.js. It connects to a running API server (usually on port 8888).
```bash
cd awesome_webui
npm install
npm run dev
```
**Sources:** [awesome_webui/package.json:6-11]()

### Feature Comparison

| Feature | Gradio WebUI | Awesome WebUI |
|---------|--------------|---------------|
| **Primary Use** | Local testing, Debugging | Production, End-users |
| **Language** | Python | TypeScript/React |
| **Audio Playback** | Standard HTML5 Audio | Streaming (MediaSource) |
| **Voice Cloning** | Single reference field | Multi-speaker groups |
| **Latency Modes** | Default | Normal / Balanced |
| **Quantization Support**| CLI-based via `quantize.py` | Backend-integrated |

**Sources:** [tools/run_webui.py:104-107](), [awesome_webui/src/App.tsx:54-107](), [tools/llama/quantize.py:190-209]()

---

# Page: API Server

# API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fish_speech/inference_engine/__init__.py
- fish_speech/inference_engine/reference_loader.py
- fish_speech/inference_engine/vq_manager.py
- fish_speech/text/__init__.py
- fish_speech/text/clean.py
- fish_speech/utils/schema.py
- tools/api_server.py
- tools/server/api_utils.py
- tools/server/inference.py
- tools/server/model_utils.py
- tools/server/views.py
- tools/webui/__init__.py

</details>



The API Server provides a RESTful HTTP interface for Fish Speech TTS functionality, enabling programmatic access to text-to-speech generation, audio encoding/decoding, and reference voice management. It serves as the backend for production deployments and integration with external applications.

## Architecture Overview

The API server is built on the Kui ASGI framework and follows a layered architecture with clear separation of concerns:

```mermaid
graph TB
    subgraph "Client_Layer"
        [HTTPClient]
        [tools/api_client.py]
    end
    
    subgraph "API_Server_Layer"
        ["Kui(app)"]
        ["tools/server/views.py:routes"]
        ["api_auth (Middleware)"]
        ["CORSConfig"]
    end
    
    subgraph "Business_Logic_Layer"
        ["ModelManager"]
        ["TTSInferenceEngine"]
        ["ReferenceLoader"]
    end
    
    subgraph "Model_Layer"
        ["llama_queue"]
        ["decoder_model (DAC)"]
    end
    
    [HTTPClient] --> ["Kui(app)"]
    [tools/api_client.py] --> ["Kui(app)"]
    ["Kui(app)"] --> ["api_auth (Middleware)"]
    ["api_auth (Middleware)"] --> ["CORSConfig"]
    ["CORSConfig"] --> ["tools/server/views.py:routes"]
    ["tools/server/views.py:routes"] --> ["ModelManager"]
    ["ModelManager"] --> ["TTSInferenceEngine"]
    ["ModelManager"] --> ["ReferenceLoader"]
    ["TTSInferenceEngine"] --> ["llama_queue"]
    ["TTSInferenceEngine"] --> ["decoder_model (DAC)"]
    ["ReferenceLoader"] --> ["decoder_model (DAC)"]
```

Sources: [tools/api_server.py:9-77](), [tools/server/views.py:58-206](), [fish_speech/inference_engine/reference_loader.py:23-35](), [tools/api_server.py:87-97]()

## Core Components

### API Class
The main `API` class in `tools/api_server.py` serves as the application factory, configuring the ASGI app with routes, middleware, and state management. It handles the dependency injection of the `ModelManager` into the application state during the `on_startup` lifecycle event [tools/api_server.py:35-85]().

```mermaid
graph LR
    ["API.__init__"] --> ["parse_args"]
    ["API.__init__"] --> ["api_auth (verify/passthrough)"]
    ["API.__init__"] --> ["Kui (app)"]
    ["API.__init__"] --> ["app.state (Lock/Device)"]
    ["Kui (app)"] -- "on_startup" --> ["initialize_app"]
    ["initialize_app"] --> ["ModelManager.__init__"]
```

Sources: [tools/api_server.py:35-85](), [tools/api_server.py:87-97]()

### ModelManager
The `ModelManager` handles model lifecycle and provides thread-safe access to AI models. It manages the loading of the LLaMA checkpoint and the VQGAN decoder [tools/server/model_manager.py]().

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `llama_checkpoint_path` | Path to Text-to-semantic model | `--llama-checkpoint-path` |
| `decoder_model` | VQ-GAN audio codec (DAC) | `--decoder-checkpoint-path` |
| `tts_inference_engine` | Unified inference interface | `TTSInferenceEngine` |

Sources: [tools/api_server.py:87-97](), [tools/server/api_utils.py:21-43]()

## HTTP Endpoints

The server exposes the following REST endpoints defined in `tools/server/views.py`:

### Health and UI
- **GET** `/ui` - Serves the Awesome WebUI index page if built [tools/server/views.py:61-72]().
- **GET/POST** `/v1/health` - Service health status [tools/server/views.py:75-84]().

### Text-to-Speech Generation  
- **POST** `/v1/tts` - Generate speech from text [tools/server/views.py:146-206]().
- **Request**: `ServeTTSRequest` schema [fish_speech/utils/schema.py:81-104]().
- **Response**: Audio file (streaming or complete).
- **Text Cleaning**: The server utilizes `clean_text` to strip emojis and normalize symbols [fish_speech/text/clean.py:24-37]().

### VQ-GAN Audio Processing
- **POST** `/v1/vqgan/encode` - Encodes audio bytes into VQ tokens using `cached_vqgan_batch_encode` [tools/server/views.py:86-113]().
- **POST** `/v1/vqgan/decode` - Decodes VQ tokens into audio bytes using `batch_vqgan_decode` [tools/server/views.py:115-144]().

### Reference Voice Management
Managed via the `ReferenceLoader` class [fish_speech/inference_engine/reference_loader.py:23-28]():
- **POST** `/v1/references/add` - Add new reference voice [tools/server/views.py:208-259]().
- **GET** `/v1/references/list` - List available reference IDs via `ReferenceLoader.list_reference_ids` [tools/server/views.py:261-274]().
- **DELETE** `/v1/references/delete` - Remove reference voice [tools/server/views.py:276-304]().

```mermaid
graph TD
    ["ServeTTSRequest"] --> ["Validate max_text_length"]
    ["Validate max_text_length"] --> ["api_auth Check"]
    ["api_auth Check"] --> ["Access app.state.model_manager"]
    ["app.state.model_manager"] --> ["TTSInferenceEngine.inference"]
    ["TTSInferenceEngine.inference"] --> ["StreamCheck"]
    ["StreamCheck"] -- "streaming=true" --> ["StreamResponse (inference_async)"]
    ["StreamCheck"] -- "streaming=false" --> ["Buffer & sf.write"]
    
    ["AddReferenceRequest"] --> ["UploadFile Handle"]
    ["UploadFile Handle"] --> ["ReferenceLoader.add_reference"]
```

Sources: [tools/server/views.py:146-206](), [tools/server/views.py:208-259](), [fish_speech/inference_engine/reference_loader.py:155-190](), [fish_speech/inference_engine/reference_loader.py:191-205]()

## Authentication and Security

### Bearer Token Authentication
The server supports optional bearer token authentication configured via `--api-key`. If provided, the `api_auth` middleware validates the `Authorization: Bearer <token>` header using `kui.security.bearer_auth` [tools/api_server.py:39-51]().

### CORS Configuration
Cross-Origin Resource Sharing is enabled by default using `CORSConfig()` to support web-based clients [tools/api_server.py:76]().

## Request/Response Formats

The API supports content negotiation between JSON and MessagePack formats:

### Content Type Support
| Format | Content-Type | Implementation |
|--------|-------------|----------|
| JSON | `application/json` | `MsgPackRequest` [tools/server/api_utils.py:58-60]() |
| MessagePack | `application/msgpack` | `MsgPackRequest` [tools/server/api_utils.py:55-57]() |
| Multipart | `multipart/form-data` | `MsgPackRequest` [tools/server/api_utils.py:61-63]() |

### Format Selection
The `MsgPackRequest` class handles format detection and parsing [tools/server/api_utils.py:46-70](). For responses, `format_response` uses `wants_json` to determine if the client prefers `application/json` or `application/msgpack` based on headers or query parameters [tools/server/api_utils.py:96-152]().

## Streaming Support

### Real-time Audio Streaming
The TTS endpoint supports streaming audio generation:

- **Streaming Mode**: Returns `StreamResponse` using `inference_async` which yields raw audio chunks from the `TTSInferenceEngine` [tools/server/views.py:173-180]().
- **Batch Mode**: Generates the full audio, writes to a `io.BytesIO` buffer using `soundfile.write`, and returns it via an async generator [tools/server/views.py:182-197]().
- **Constraint**: Streaming currently only supports the `wav` format [tools/server/views.py:166-171]().

Sources: [tools/server/views.py:173-197](), [tools/server/api_utils.py:72-77]()

## Deployment and Configuration

### Command Line Options
Configured in `parse_args` [tools/server/api_utils.py:21-43]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--listen` | `127.0.0.1:8080` | Host and port binding |
| `--workers` | `1` | Number of Uvicorn worker processes |  
| `--device` | `cuda` | Hardware accelerator (cuda, cpu, etc.) |
| `--half` | `False` | Use FP16 precision |
| `--compile` | `False` | Enable `torch.compile` optimization |
| `--api-key` | `None` | Optional security token |

### Worker Model
Each Uvicorn worker process created has its own memory space. Models are not shared between processes; each worker initializes its own `ModelManager` [tools/api_server.py:115-118](). Multiprocessing uses the `spawn` start method to ensure compatibility with CUDA [tools/api_server.py:126]().

Sources: [tools/api_server.py:115-145](), [tools/server/api_utils.py:21-43]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/en/index.md

</details>



This page covers advanced optimization techniques, internationalization features, and voice control capabilities for power users of Fish Audio S2. It serves as a high-level entry point for deep dives into performance tuning and sophisticated synthesis control.

For basic usage, see [Usage Guide](#4). For component details, see [Core Components](#3).

## Overview

Fish Audio S2 provides three categories of advanced features:

- **Model Quantization and Optimization**: `torch.compile` acceleration for significant speedups, int8/int4 weight-only quantization via `quantize.py`, and production-ready streaming integration via SGLang-Omni and vLLM-Omni [README.md:64-67]().
- **Internationalization**: A robust i18n system using locale JSON files for UI translation and native support for over 80 languages in the model itself [README.md:78]().
- **Voice Control and Reference Audio**: Advanced speech control via reference audio cloning (5-10 second samples), multi-speaker tokens, and 15,000+ paralinguistic markers like `[whisper]` or `[excited]` [README.md:113-116]().

## Advanced Configuration Architecture

The system manages complex inference and optimization settings through the `ModelManager` and specialized request schemas.

### Configuration and Model Management
The following diagram illustrates how the `ModelManager` orchestrates high-level system components and optimization flags.

```mermaid
graph TB
    subgraph "API_&_UI_Layer"
        ["ServeTTSRequest"] -- "schema.py" --> ["ServeTTSRequest"]
        ["api_server.py"] -- "uvicorn/kui" --> ["api_server.py"]
    end
    
    subgraph "Logic_&_Management"
        ["ModelManager"] -- "model_manager.py" --> ["ModelManager"]
        ["TTSInferenceEngine"] -- "inference_engine.py" --> ["TTSInferenceEngine"]
    end
    
    subgraph "Optimization_Flags"
        ["CompileFlag"] -- "torch.compile" --> ["CompileFlag"]
        ["HalfFlag"] -- "precision_management" --> ["HalfFlag"]
        ["WeightOnlyInt8QuantHandler"] -- "quantize.py" --> ["WeightOnlyInt8QuantHandler"]
    end
    
    subgraph "Model_Backends"
        ["LlamaQueue"] -- "text2semantic" --> ["LlamaQueue"]
        ["DecoderModel"] -- "modded_dac_vq" --> ["DecoderModel"]
    end
    
    ["ServeTTSRequest"] --> ["api_server.py"]
    ["api_server.py"] --> ["ModelManager"]
    ["ModelManager"] --> ["TTSInferenceEngine"]
    
    ["ModelManager"] -- "configures" --> ["CompileFlag"]
    ["ModelManager"] -- "sets" --> ["HalfFlag"]
    ["WeightOnlyInt8QuantHandler"] -- "optimizes" --> ["LlamaQueue"]
    
    ["TTSInferenceEngine"] --> ["LlamaQueue"]
    ["TTSInferenceEngine"] --> ["DecoderModel"]
```

**Sources:** [tools/server/model_manager.py:11-50](), [tools/llama/quantize.py:190-210](), [tools/run_webui.py:60-82]()

## Performance Optimization

The system implements multiple optimization strategies that can be combined for maximum throughput and reduced latency:

- **Torch Compile**: Enabled via the `--compile` flag. It significantly reduces inference time but increases cold start time due to kernel compilation [README.md:59]().
- **Quantization**: The `QuantHandler` class and its specialized versions like `WeightOnlyInt8QuantHandler` provide primitives for `dynamically_quantize_per_channel` [tools/llama/quantize.py:22-54, 190-210](). This allows running the 4B parameter S2-Pro model on hardware with limited VRAM.
- **Precision Management**: The system supports `bf16-true` (recommended for NVIDIA 30+ series) and `16-mixed` (recommended for 10+ series). `ModelManager` defaults to `torch.bfloat16` unless `half` is specified [tools/server/model_manager.py:28]().
- **Production Serving**: For high-performance streaming, S2 Pro integrates with **SGLang-Omni** (supporting continuous batching, paged KV cache, and RadixAttention) and **vLLM-Omni** [README.md:64-67]().

For details, see [Model Quantization and Optimization](#6.1).

## Internationalization (i18n)

Fish Audio S2 is designed for a global audience, supporting native multilingual synthesis and localized user interfaces.

### i18n System Architecture
The UI localization is driven by a JSON-based translation system located in `fish_speech/i18n/locale/`.

| Language | Locale File | Support Level |
|----------|-------------|---------------|
| English | `en_US.json` | Full UI & Docs |
| Chinese | `zh_CN.json` | Full UI & Docs |
| Japanese | `ja_JP.json` | Full UI & Docs |
| Spanish | `es_ES.json` | Full UI & Docs |
| Portuguese | `pt_BR.json` | Full UI & Docs |
| Arabic | `ar_SA.json` | Full UI & Docs |

The model itself supports over 80 languages natively, having been trained on 10 million hours of audio across approximately 50 languages in its base form and expanded in Pro [README.md:74-78]().

For details, see [Internationalization](#6.2).

## Voice Control and Reference Audio

Advanced users can control the "timbre" and "style" of generated speech using the reference system and inline natural language tags.

### Inference Flow with Reference Audio
The `TTSInferenceEngine` orchestrates the generation by combining text inputs with reference audio data.

```mermaid
sequenceDiagram
    participant U as User/WebUI
    participant MM as ModelManager (model_manager.py)
    participant IE as TTSInferenceEngine (inference_engine.py)
    participant LQ as LlamaQueue (text2semantic)
    participant DM as DecoderModel (VQ-GAN)
    
    U->>MM: Request TTS with reference_audio
    MM->>IE: inference(ServeTTSRequest)
    IE->>LQ: Generate Semantic Tokens (Slow AR)
    LQ-->>IE: Semantic Tokens
    IE->>DM: Decode Tokens to Audio (Fast AR/Decoder)
    DM-->>IE: Waveform
    IE-->>U: Final Audio (.wav/.mp3)
```

**Sources:** [tools/run_webui.py:77-99](), [tools/server/model_manager.py:45-54](), [README.md:113-121]()

### Advanced Control Features
- **Rapid Voice Cloning**: Achieved by providing 10-30 seconds of reference audio for high-fidelity zero-shot cloning [README.md:78]().
- **Inline Tags**: S2 Pro supports 15,000+ unique tags for fine-grained prosody control, such as `[whisper]`, `[excited]`, `[laugh]`, or `[shouting]` [README.md:113-116]().
- **Multi-Speaker & Multi-Turn**: Natively supports alternating speakers within a single generation request using speaker tokens [README.md:80]().

For details, see [Voice Control and Reference Audio](#6.3).

## Advanced Feature Summary

| Feature | Code Entity | Description |
|---------|-------------|-------------|
| **Quantization** | `QuantHandler` [tools/llama/quantize.py:164]() | Logic for int8/int4 weight compression. |
| **Inference Engine** | `TTSInferenceEngine` [tools/run_webui.py:77]() | Core wrapper for Llama and VQ-GAN interaction. |
| **Model Management** | `ModelManager` [tools/server/model_manager.py:11]() | Handles model loading, warming up, and device allocation. |
| **Thread-Safe Inference** | `launch_thread_safe_queue` [tools/run_webui.py:60]() | Manages Llama model access in multi-threaded environments. |

**Sources:** [tools/llama/quantize.py:164](), [tools/run_webui.py:11-82](), [tools/server/model_manager.py:11-45]()

---

# Page: Model Quantization and Optimization

# Model Quantization and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/en/index.md
- fish_speech/models/text2semantic/lit_module.py
- fish_speech/models/text2semantic/llama.py
- fish_speech/train.py
- tools/llama/quantize.py
- tools/run_webui.py
- tools/server/model_manager.py

</details>



This page documents the technical implementation of optimization techniques in Fish Speech, including PyTorch compilation, weight-only quantization, and production-grade serving optimizations. These techniques aim to reduce Time-To-First-Audio (TTFA) and increase throughput for both the Slow AR (LLaMA-based) and Fast AR models.

## Model Compilation Optimization

Fish Speech leverages `torch.compile` to fuse CUDA kernels and optimize the computation graph. This is particularly effective for the autoregressive components of the system, such as the `DualARTransformer` and the `NaiveTransformer`.

### Compilation Architecture and Data Flow

The system uses `torch._inductor` configurations to maximize performance, specifically enabling coordinate descent tuning and Triton kernel naming.

```mermaid
graph TD
    subgraph "Optimization_Layer [torch._inductor.config]"
        CDT["coordinate_descent_tuning = True"]
        TUKN["triton.unique_kernel_names = True"]
        FXGC["fx_graph_cache = True"]
    end

    subgraph "Model_Entities"
        DART["DualARTransformer [fish_speech/models/text2semantic/llama.py]"]
        MOD_DAC["Transformer [fish_speech/models/dac/modded_dac.py]"]
    end

    subgraph "Execution_Engines"
        TIE["TTSInferenceEngine [fish_speech/inference_engine.py]"]
        MM["ModelManager [tools/server/model_manager.py]"]
        RWUI["run_webui.py"]
    end

    CDT --> TIE
    TUKN --> TIE
    FXGC --> TIE
    TIE --> DART
    TIE --> MOD_DAC
    MM --> TIE
    RWUI --> TIE
```

Sources: [fish_speech/models/text2semantic/inference.py:27-31](), [tools/server/model_manager.py:45-50](), [tools/run_webui.py:77-82]()

### Implementation Details
*   **Kernel Fusion**: By setting `torch._inductor.config.coordinate_descent_tuning = True`, the compiler optimizes kernel parameters for the specific hardware [fish_speech/models/text2semantic/inference.py:27]().
*   **Static Graph Requirement**: The generation logic in `inference.py` is designed to avoid Python-side data-dependent branching where possible to ensure compatibility with `torch.compile` [fish_speech/models/text2semantic/inference.py:137-144]().
*   **SDPA Backend**: During decoding, the system can explicitly use the `MATH` backend for Scaled Dot Product Attention (SDPA) via `sdpa_kernel` to maintain stability during compiled loops [fish_speech/models/text2semantic/inference.py:210]().
*   **KV Cache Management**: The `KVCache` class uses `register_buffer` to maintain state across steps, allowing `torch.compile` to treat the cache as a persistent tensor [fish_speech/models/text2semantic/llama.py:196-212]().

## Model Quantization

To reduce memory footprint and improve memory bandwidth limited operations, Fish Speech provides utilities for weight-only quantization in `tools/llama/quantize.py`.

### Weight-Only Int8/Int4 Quantization

The `QuantHandler` classes provide the logic for converting standard `nn.Linear` layers into quantized versions.

| Class | Method | Description |
|-------|--------|-------------|
| `WeightOnlyInt8QuantHandler` | `create_quantized_state_dict` | Performs per-channel symmetric dynamic quantization on weights, mapping FP32/BF16 to Int8 [tools/llama/quantize.py:195-205](). |
| `WeightOnlyInt8Linear` | `forward` | Implements runtime dequantization and multiplication using `torch.ops.aten._weight_int8_mm` [tools/llama/quantize.py:241-247](). |
| `WeightOnlyInt4QuantHandler` | `group_quantize_tensor` | Implements group-wise quantization (default `groupsize=128`) for higher compression ratios [tools/llama/quantize.py:130-134](). |

### Quantization Logic Flow

```mermaid
flowchart LR
    subgraph "Quantization_Process [tools/llama/quantize.py]"
        Input["nn.Linear Weights"]
        DQPC["dynamically_quantize_per_channel"]
        GSQP["get_group_qparams (Int4)"]
        Output["Quantized State Dict"]
    end

    subgraph "Runtime_Conversion"
        RLWO["replace_linear_weight_only_int8_per_channel"]
        WOI8L["WeightOnlyInt8Linear"]
    end

    Input --> DQPC
    Input --> GSQP
    DQPC --> Output
    GSQP --> Output
    Output --> RLWO
    RLWO --> WOI8L
```

Sources: [tools/llama/quantize.py:22-54](), [tools/llama/quantize.py:57-75](), [tools/llama/quantize.py:178-187]()

## Production Optimization (SGLang & Serving)

For high-concurrency production environments, Fish Speech supports advanced serving paths like SGLang and vLLM-Omni, which provide features like continuous batching and RadixAttention.

### SGLang Integration
Fish Speech S2-Pro is integrated with **SGLang-Omni**, enabling production-grade features:
*   **Continuous Batching**: Processes multiple requests simultaneously even if they start at different times.
*   **RadixAttention**: Prefix caching for reference audio tokens, significantly reducing TTFA for long conversations [docs/en/index.md:62-63]().
*   **CUDA Graph Replay**: Minimizes CPU overhead for small batch inference.

### API Server and WebUI Optimization
The `ModelManager` and `TTSInferenceEngine` handle the lifecycle of optimized models in the native Python environment.

*   **Thread-Safe Queues**: The LLaMA model is managed via `launch_thread_safe_queue`, which uses a background thread to process requests, ensuring that the model's GPU state is not corrupted by concurrent access [tools/server/model_manager.py:61-66](), [tools/run_webui.py:60-65]().
*   **Warm-up**: The `ModelManager.warm_up` function executes a dummy `ServeTTSRequest` upon startup to trigger CUDA graph capture and kernel compilation [tools/server/model_manager.py:80-93](), [tools/run_webui.py:84-99]().
*   **Precision Management**: Models default to `torch.bfloat16` but can be switched to `torch.half` (FP16) via the `--half` flag to reduce VRAM usage [tools/server/model_manager.py:28](), [tools/run_webui.py:46]().

### Inference Data Flow

```mermaid
sequenceDiagram
    participant MM as ModelManager [tools/server/model_manager.py]
    participant TIE as TTSInferenceEngine [fish_speech/inference_engine.py]
    participant LTQ as launch_thread_safe_queue
    participant DART as DualARTransformer [fish_speech/models/text2semantic/llama.py]

    MM->>TIE: inference(ServeTTSRequest)
    TIE->>LTQ: put(InferenceRequest)
    LTQ->>DART: forward(inputs, key_padding_mask)
    DART-->>LTQ: DualARTransformerOutput
    LTQ-->>TIE: Generated Tokens
    TIE-->>MM: Audio Stream
```

Sources: [tools/server/model_manager.py:45-54](), [fish_speech/models/text2semantic/lit_module.py:118-126](), [fish_speech/models/text2semantic/llama.py:28-55]()

## Performance Summary

| Technique | Implementation | Impact |
|-----------|----------------|--------|
| **torch.compile** | `torch.compile(model)` | Significant speedup in token generation through fused kernels [tools/run_webui.py:64-65](). |
| **Int8 Quantization** | `WeightOnlyInt8QuantHandler` | ~50% VRAM reduction for linear weights [tools/llama/quantize.py:190-205](). |
| **KV Cache** | `KVCache` in `llama.py` | Prevents redundant computation of previous tokens during AR decoding [fish_speech/models/text2semantic/llama.py:196-212](). |
| **SGLang-Omni** | External Integration | Enables paged KV cache and continuous batching for high throughput [docs/en/index.md:62-63](). |
| **Mixed Precision** | `torch.bfloat16` / `torch.half` | Balances numerical stability and memory bandwidth [tools/server/model_manager.py:28](). |

Sources: [fish_speech/models/text2semantic/llama.py:196-212](), [tools/llama/quantize.py:190-210](), [docs/en/index.md:62-63]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/ja/inference.md
- docs/ko/inference.md
- docs/pt/inference.md
- fish_speech/i18n/__init__.py
- fish_speech/i18n/core.py
- fish_speech/i18n/locale/ar_SA.json
- fish_speech/i18n/locale/en_US.json
- fish_speech/i18n/locale/es_ES.json
- fish_speech/i18n/locale/ja_JP.json
- fish_speech/i18n/locale/ko_KR.json
- fish_speech/i18n/locale/pt_BR.json
- fish_speech/i18n/locale/zh_CN.json
- fish_speech/i18n/scan.py
- mkdocs.yml

</details>



This document covers the internationalization (i18n) features of Fish Audio S2, including the automated UI translation system, multi-language documentation architecture, and native multilingual model capabilities.

## Overview

Fish Audio S2 provides comprehensive internationalization support across three independent layers:

1.  **UI Localization Engine**: A Python-based automated translation system using JSON locale files and AST scanning.
2.  **Documentation System**: MkDocs-based multilingual documentation with an `i18n` plugin and language selector.
3.  **Native Multilingual Model**: Core TTS model trained on 80+ languages supporting direct text-to-speech without language-specific phoneme converters.

## UI Translation System Architecture

The UI translation system is designed for developer efficiency, using a "scan-and-update" workflow. It extracts translatable strings directly from the source code and manages synchronization between the English baseline and other language files.

### Translation Management Flow

The system uses `fish_speech/i18n/scan.py` to maintain consistency across all locale files.

**Title: Automated i18n String Extraction and Sync**

```mermaid
graph TD
    subgraph "Code Entity Space"
        py_files["*.py files<br/>(fish_speech/, tools/)"]
        i18n_call["i18n('String')<br/>Function Call"]
    end

    subgraph "Processing Logic"
        scan_py["fish_speech/i18n/scan.py"]
        ast_parse["ast.parse()<br/>Abstract Syntax Tree"]
        extract_fn["extract_i18n_strings()"]
    end

    subgraph "Data Storage"
        en_json["locale/en_US.json<br/>(Standard/Baseline)"]
        other_jsons["locale/*.json<br/>(zh_CN, ja_JP, ko_KR, etc.)"]
    end

    py_files --> scan_py
    scan_py --> ast_parse
    ast_parse --> extract_fn
    extract_fn --> i18n_call
    
    i18n_call -- "Update Keys" --> en_json
    en_json -- "Sync Keys" --> other_jsons
    other_jsons -- "Mark Missing" --> missing_tag["#!Missing String"]
```

The `extract_i18n_strings` function in `scan.py` uses the `ast` module to find all calls to the `i18n()` function [fish_speech/i18n/scan.py:12-27](). It then updates `en_US.json` with new keys [fish_speech/i18n/scan.py:71-73]() and synchronizes other language files by adding missing keys prefixed with `#!` [fish_speech/i18n/scan.py:101-103]().

Sources: [fish_speech/i18n/scan.py:12-27](), [fish_speech/i18n/scan.py:34-45](), [fish_speech/i18n/scan.py:90-120]()

### Runtime Translation Loading

At runtime, the `I18nAuto` class handles automatic language detection and string replacement.

**Title: Runtime i18n Resolution Logic**

```mermaid
graph LR
    subgraph "Detection"
        local_file[".locale file"]
        sys_locale["locale.getdefaultlocale()"]
    end

    subgraph "Entity: I18nAuto"
        init_logic["__init__"]
        lang_map["self.language_map"]
        call_method["__call__(key)"]
    end

    subgraph "Output"
        translated["Translated String"]
        fallback["Original Key"]
    end

    local_file --> init_logic
    sys_locale --> init_logic
    init_logic --> lang_map
    
    lang_map --> call_method
    call_method -- "Key Found" --> translated
    call_method -- "Key Missing" --> fallback
```

The `I18nAuto` class first checks for a `.locale` file; if absent, it falls back to the system default locale [fish_speech/i18n/core.py:17-25](). The `__call__` method implements the translation lookup, returning the original key if no translation exists [fish_speech/i18n/core.py:33-34]().

Sources: [fish_speech/i18n/core.py:5-40]()

## Locale File Structure

Each supported language has a corresponding JSON file in `fish_speech/i18n/locale/`. These files contain key-value pairs where the key is the English source string.

| Language | File Path | Sample Translation (Generate) |
| :--- | :--- | :--- |
| English | `en_US.json` | `"Generate"` [fish_speech/i18n/locale/en_US.json:27]() |
| Chinese | `zh_CN.json` | `"生成"` [fish_speech/i18n/locale/zh_CN.json:27]() |
| Japanese | `ja_JP.json` | `"生成"` [fish_speech/i18n/locale/ja_JP.json:27]() |
| Spanish | `es_ES.json` | `"Generar"` [fish_speech/i18n/locale/es_ES.json:27]() |
| Portuguese | `pt_BR.json` | `"Gerar"` [fish_speech/i18n/locale/pt_BR.json:31]() |
| Korean | `ko_KR.json` | `"생성"` [fish_speech/i18n/locale/ko_KR.json:27]() |
| Arabic | `ar_SA.json` | `"توليد"` [fish_speech/i18n/locale/ar_SA.json:27]() |

Sources: [fish_speech/i18n/locale/en_US.json:1-120](), [fish_speech/i18n/locale/zh_CN.json:1-120](), [fish_speech/i18n/locale/ja_JP.json:1-120](), [fish_speech/i18n/locale/es_ES.json:1-110](), [fish_speech/i18n/locale/pt_BR.json:1-110](), [fish_speech/i18n/locale/ko_KR.json:1-120](), [fish_speech/i18n/locale/ar_SA.json:1-120]()

## Documentation Localization

The documentation system uses the `mkdocs-static-i18n` plugin to manage multi-language content. The configuration in `mkdocs.yml` defines the structure and available languages.

### MkDocs i18n Configuration

The documentation is organized into language-specific folders [mkdocs.yml:77]().

| Language | Locale | Name | Build Status |
| :--- | :--- | :--- | :--- |
| English | `en` | English | Default [mkdocs.yml:81]() |
| Chinese | `zh` | 简体中文 | [mkdocs.yml:83-85]() |
| Japanese | `ja` | 日本語 | [mkdocs.yml:92-94]() |
| Portuguese | `pt` | Português (Brasil) | [mkdocs.yml:101-103]() |
| Korean | `ko` | 한국어 | [mkdocs.yml:110-112]() |
| Arabic | `ar` | العربية | [mkdocs.yml:119-121]() |

### Search Plugin Optimization

The search plugin is configured with multi-language support and a custom separator to handle tokenization across different scripts [mkdocs.yml:67-75]().

Sources: [mkdocs.yml:66-127]()

## Native Multilingual Model Capabilities

The underlying Fish Speech model architecture (Dual-AR) is designed to be language-agnostic. It treats different languages as different distributions within the same semantic space.

-   **Zero-Shot Multilingualism**: The model can generate speech in languages it has seen during training without explicit language tags.
-   **Code-Switching**: The model can transition between languages (e.g., English and Chinese) within a single sentence due to its native multilingual training.
-   **Supported Languages**: Natively supports 80+ languages including Tier 1 languages (English, Chinese, Japanese) with high-fidelity and Tier 2 languages with varying levels of data density.
-   **Multilingual Inference**: Command-line and WebUI interfaces support passing multilingual text directly to the inference scripts as documented in various language guides [docs/ja/inference.md:31-36](), [docs/pt/inference.md:31-36](), [docs/ko/inference.md:31-36]().

Sources: [docs/ja/inference.md:1-55](), [docs/pt/inference.md:1-55](), [docs/ko/inference.md:1-55]()

## Adding New Language Support

### 1. Adding a New UI Language
1.  Run `python fish_speech/i18n/scan.py` to ensure `en_US.json` is up to date [fish_speech/i18n/scan.py:50-75]().
2.  Create a new JSON file (e.g., `fr_FR.json`) in `fish_speech/i18n/locale/`.
3.  The `scan.py` script will automatically populate it with `#!` prefixed keys from the baseline English file [fish_speech/i18n/scan.py:101-103]().
4.  Translate the values and remove the `#!` prefix.

### 2. Adding a New Documentation Language
1.  Create a new folder in `docs/` (e.g., `docs/fr/`).
2.  Translate the markdown files (e.g., `index.md`, `install.md`, `inference.md`).
3.  Update `mkdocs.yml` under `plugins -> i18n -> languages` to include the new locale [mkdocs.yml:78-127]().
4.  Add the new locale to the `search` plugin language list to enable localized indexing [mkdocs.yml:69-75]().

Sources: [fish_speech/i18n/scan.py:90-120](), [mkdocs.yml:66-127]()

---

# Page: Voice Control and Reference Audio

# Voice Control and Reference Audio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- API_FLAGS.txt
- docs/en/index.md
- fish_speech/content_sequence.py
- fish_speech/conversation.py
- fish_speech/inference_engine/__init__.py
- fish_speech/inference_engine/reference_loader.py
- fish_speech/inference_engine/vq_manager.py
- fish_speech/models/dac/inference.py
- fish_speech/text/clean.py
- fish_speech/tokenizer.py
- tools/server/views.py
- tools/webui/__init__.py

</details>



This page details the advanced speech control mechanisms in Fish Speech S2, focusing on the integration of natural language instructions, reference audio for voice cloning, and multi-speaker/multi-turn dialogue management using the system's multimodal sequence handling.

## Overview

Fish Speech S2 Pro utilizes a **Dual-Autoregressive (Dual-AR)** architecture to achieve fine-grained control over prosody and emotion. Unlike traditional TTS systems that rely on fixed emotion IDs, S2 Pro treats emotional and paralinguistic instructions as part of the semantic token stream, allowing for sub-word level control using natural language tags.

### System Data Flow
The following diagram bridges the gap between natural language inputs and the core code entities responsible for processing them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        InputText["'Hello!' [laughing] 'How are you?'"]
        RefAudio["Reference Audio (.wav/.mp3)"]
    end

    subgraph "Code Entity Space (fish_speech/)"
        Tokenizer["FishTokenizer<br/>(fish_speech/tokenizer.py)"]
        RefLoader["ReferenceLoader<br/>(fish_speech/inference_engine/reference_loader.py)"]
        InferenceEngine["TTSInferenceEngine<br/>(fish_speech/inference_engine/__init__.py)"]
        VQManager["VQManager<br/>(fish_speech/inference_engine/vq_manager.py)"]
        ContentSeq["ContentSequence<br/>(fish_speech/content_sequence.py)"]
    end

    InputText --> Tokenizer
    RefAudio --> RefLoader
    Tokenizer --> ContentSeq
    RefLoader --> VQManager
    VQManager --> ContentSeq
    ContentSeq --> InferenceEngine
```
Sources: `docs/en/index.md:109-116`(), `fish_speech/inference_engine/__init__.py:22-38`(), `fish_speech/content_sequence.py:76-85`()

## Natural Language Inline Control

S2 Pro supports localized control over speech generation by embedding natural-language instructions directly within the text. Rather than relying on a fixed set of predefined tags, S2 accepts free-form textual descriptions—such as `[whisper in small voice]`, `[professional broadcast tone]`, or `[pitch up]`—allowing open-ended expression control at the word level [docs/en/index.md:107-110]().

### Text Cleaning and Processing
Before generation, text is cleaned to ensure consistent tag parsing and punctuation handling. The `clean_text` function in `fish_speech/text/clean.py` handles:
*   Stripping leading/trailing whitespace [fish_speech/text/clean.py:26-26]().
*   Normalizing Chinese symbols (e.g., ‘, ’) to English counterparts [fish_speech/text/clean.py:28-29]().
*   Removing emojis via `EMOJI_REGEX` to prevent tokenizer errors [fish_speech/text/clean.py:31-32]().
*   Collapsing continuous periods or commas to single instances [fish_speech/text/clean.py:34-35]().

Sources: `docs/en/index.md:113-116`(), `fish_speech/text/clean.py:24-37`()

## Reference Audio and Voice Cloning

Fish Speech S2 supports **Rapid Voice Cloning** using short samples (10-30 seconds recommended). The system extracts VQ tokens from reference audio to condition the generation process.

### Reference Loading Architecture

The `ReferenceLoader` class manages the lifecycle of reference materials, while `VQManager` handles the conversion between audio waveforms and VQ indices.

```mermaid
sequenceDiagram
    participant API as "tools/server/views.py"
    participant RL as "ReferenceLoader"
    participant VQM as "VQManager"
    participant DAC as "modded_dac.py"

    API->>RL: "load_by_id or load_by_hash"
    RL->>VQM: "encode_reference(audio_bytes)"
    VQM->>DAC: "encode(waveform)"
    DAC-->>VQM: "VQ Indices (Tokens)"
    VQM-->>RL: "prompt_tokens"
    RL-->>API: "prompt_tokens & prompt_texts"
```
Sources: `fish_speech/inference_engine/reference_loader.py:62-131`(), `fish_speech/inference_engine/vq_manager.py:24-53`(), `tools/server/views.py:146-155`()

### Key Components
*   **`ReferenceLoader`**: Manages the cache for reference audio and text. It can load references by a unique ID (from the `references/` directory) or by a SHA256 hash of the audio content to avoid redundant encoding [fish_speech/inference_engine/reference_loader.py:23-30]().
*   **`VQManager.encode_reference`**: Orchestrates audio loading and VQ encoding. It resamples audio to the decoder's required rate and uses the `DAC` model to generate semantic indices [fish_speech/inference_engine/vq_manager.py:24-48]().
*   **Storage**: References are organized in a `references/` subdirectory. Each speaker ID is a folder containing audio files and matching `.lab` transcription files [fish_speech/inference_engine/reference_loader.py:70-74](), [fish_speech/inference_engine/reference_loader.py:171-184]().

Sources: `fish_speech/inference_engine/reference_loader.py:155-189`(), `fish_speech/inference_engine/vq_manager.py:31-45`()

## Multi-Speaker and Multi-Turn Generation

S2 Pro natively supports complex conversational structures through speaker tokens and the `ContentSequence` system.

### ContentSequence and Multi-Speaker Tokens
The `ContentSequence` class handles interleaved multimodal formats, such as `<|speaker:i|> TEXT VQ <|im_end|>` [fish_speech/content_sequence.py:76-80]().
*   **Speaker Tokens**: Use `<|speaker:ID|>` to switch between different voices in a single generation session [fish_speech/content_sequence.py:141-143]().
*   **Part Types**: The sequence is composed of `TextPart`, `VQPart`, and `AudioPart` objects [fish_speech/content_sequence.py:24-53]().
*   **Modality Markers**: The system uses specific tokens like `<|text|>`, `<|voice|>`, and `<|interleave|>` to signal the current generation mode to the transformer [fish_speech/tokenizer.py:22-33]().

### Conversation and Context Handling
The `Conversation` class manages multiple `Message` objects (role: system, user, or assistant) and compiles them into a single `ContentSequence` [fish_speech/conversation.py:20-34]().
*   **IM Tokens**: Messages are wrapped in `<|im_start|>` and `<|im_end|>` tokens to define turn boundaries [fish_speech/conversation.py:49-75]().
*   **Inference Engine**: `TTSInferenceEngine` accepts a `ServeTTSRequest`, loads prompt tokens/texts via `ReferenceLoader`, and sends them to the LLAMA queue for processing [fish_speech/inference_engine/__init__.py:40-65]().

| Feature | Implementation | Role |
| :--- | :--- | :--- |
| **Iterative Prompt** | `chunk_length > 0` | Enables context-aware generation for long-form text [fish_speech/inference_engine/__init__.py:160-161](). |
| **Streaming** | `InferenceResult(code="segment")` | Returns audio segments as they are decoded for low-latency applications [fish_speech/inference_engine/__init__.py:111-117](). |
| **VQ Decoding** | `decode_vq_tokens` | Converts generated VQ indices back into audio waveforms using the DAC decoder [fish_speech/inference_engine/vq_manager.py:16-22](). |

Sources: `fish_speech/conversation.py:39-77`(), `fish_speech/inference_engine/__init__.py:144-177`(), `fish_speech/content_sequence.py:154-180`()

## API and WebUI Integration

### Server-Side Processing
The `tools/server/views.py` file exposes the `/v1/tts` endpoint, which acts as the primary entry point for voice control:
1.  **Request Handling**: Receives a `ServeTTSRequest` containing text and reference data [tools/server/views.py:146-147]().
2.  **Model Management**: Accesses the `TTSInferenceEngine` via the `ModelManager` [tools/server/views.py:152-155]().
3.  **Reference Addition**: New voices can be added dynamically via the `/v1/references/add` endpoint, which saves the audio and `.lab` file to the local filesystem [tools/server/views.py:208-214]().

### Gradio WebUI Usage
The Gradio-based interface (`tools/webui/__init__.py`) provides interactive controls:
*   **Reference Audio**: Users can upload a 5-10 second clip or specify a `reference_id` to use cached voices [tools/webui/__init__.py:81-92]().
*   **Generation Parameters**: Sliders for `top_p`, `temperature`, and `repetition_penalty` allow fine-tuning of the speech's expressiveness and stability [tools/webui/__init__.py:51-74]().

Sources: `tools/server/views.py:173-197`(), `tools/webui/__init__.py:136-153`()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build-docker-image.yml
- .github/workflows/docs.yml
- .pre-commit-config.yaml
- dockerfile.dev
- docs/CNAME
- docs/stylesheets/extra.css
- fish_speech/datasets/protos/text-data.proto
- fish_speech/datasets/protos/text_data_pb2.py
- fish_speech/datasets/protos/text_data_stream.py
- fish_speech/utils/rich_utils.py
- pyrightconfig.json

</details>



This document provides high-level resources for developers contributing to or extending the Fish Audio S2 codebase. It covers the repository organization, automated CI/CD workflows, and the specialized development tooling used to maintain code quality across the project.

For deep dives into specific areas, refer to the following child pages:
- **[Project Structure](#7.1)**: Detailed breakdown of the repository organization, including key directories like `fish_speech/` and `tools/`, and data formats such as `.protos` and `.npy`.
- **[CI/CD and GitHub Workflows](#7.2)**: Documentation of automated pipelines for Docker image builds (CUDA/CPU) and documentation deployment.
- **[Development Tools and Workflow](#7.3)**: Guide to pre-commit hooks, configuration visualization with `rich_utils`, and logging setup.

## Development Workflow Overview

The Fish Audio S2 development environment is designed for high-performance ML workflows, utilizing `uv` for fast dependency management and `pre-commit` for code standardization. For intensive development, a `dockerfile.dev` is provided which includes a full suite of build tools, `ffmpeg`, and the `protobuf-compiler` [dockerfile.dev:6-24]().

### Code Quality and Automation

The project enforces strict standards via `.pre-commit-config.yaml`. This ensures that all contributions adhere to the same formatting and linting rules before they are committed to the repository.

**Pre-commit Pipeline Logic:**

```mermaid
graph TD
    subgraph "Local_Development"
        dev_code["Developer Code"] --> pc_run["pre-commit run"]
        pc_run --> isort_hook["isort (black profile)"]
        isort_hook --> black_hook["black formatter"]
        black_hook --> check_hooks["YAML/JSON/End-of-file Validators"]
        check_hooks --> size_hook["check-added-large-files (5MB limit)"]
    end

    subgraph "Codebase_Standards"
        isort_hook -.-> isort_cfg[".pre-commit-config.yaml:8-9"]
        black_hook -.-> black_cfg[".pre-commit-config.yaml:14"]
        size_hook -.-> size_cfg[".pre-commit-config.yaml:24-25"]
    end

    size_hook --> commit_success["Git Commit Success"]
```

Sources: [.pre-commit-config.yaml:1-26](), [dockerfile.dev:1-38]()

## Configuration and Debugging

Fish Audio S2 uses a hierarchical configuration system (Hydra) integrated with `rich` for developer-friendly console output. This allows for complex experiment tracking while maintaining readability.

### Rich Configuration Utilities

The utility module `fish_speech/utils/rich_utils.py` provides tools to visualize the active configuration tree and enforce experiment tagging, which is critical for large-scale training runs.

**Configuration Visualization Flow:**

```mermaid
graph LR
    subgraph "Hydra_Config_System"
        cfg_obj["DictConfig (OmegaConf)"]
    end

    subgraph "rich_utils.py"
        print_tree["print_config_tree()"]
        enforce_tags["enforce_tags()"]
    end

    subgraph "Output_Entities"
        console["Rich Console Tree"]
        log_file["config_tree.log"]
        tag_file["tags.log"]
    end

    cfg_obj --> print_tree
    cfg_obj --> enforce_tags
    print_tree --> console
    print_tree --> log_file
    enforce_tags --> tag_file
```

**Key Developer Functions:**
- `print_config_tree`: Recursively prints the Hydra config using `rich.tree`, following a specific order for components like `data`, `model`, and `trainer` [fish_speech/utils/rich_utils.py:16-40]().
- `enforce_tags`: Ensures that every training run has associated metadata tags to prevent "anonymous" experiments, prompting the user if none are found [fish_speech/utils/rich_utils.py:82-95]().
- `rank_zero_only`: A decorator used to ensure these utilities only run on the master process during distributed training [fish_speech/utils/rich_utils.py:15]().

Sources: [fish_speech/utils/rich_utils.py:1-101]()

## Infrastructure and Environments

The project provides multiple entry points for development, ranging from local Python environments (configured via `pyrightconfig.json` [pyrightconfig.json:1-7]()) to multi-stage Docker containers and automated documentation deployment.

### CI/CD and Dockerization
The repository uses GitHub Actions to automate image builds and documentation hosting. Docker builds support both `webui` and `server` targets across `cuda` and `cpu` backends [.github/workflows/build-docker-image.yml:13-16]().

| Workflow | Trigger | Purpose |
| :--- | :--- | :--- |
| **Build Docker Images** | Push to `main` or tags `v*` | Builds and pushes multi-arch images to Docker Hub [.github/workflows/build-docker-image.yml:3-8]() |
| **Docs Deployment** | Push to `docs/**` or `mkdocs.yml` | Deploys documentation to `speech.fish.audio` via `mkdocs gh-deploy` [.github/workflows/docs.yml:2-33](), [docs/CNAME:1]() |

The `build-docker-image.yml` workflow dynamically sets build arguments like `UV_EXTRA` to ensure the correct PyTorch version (e.g., `cu126` for CUDA) is installed [.github/workflows/build-docker-image.yml:56-58]().

Sources: [.github/workflows/build-docker-image.yml:1-79](), [.github/workflows/docs.yml:1-34](), [docs/CNAME:1](), [pyrightconfig.json:1-7]()

## Data Serialization

For high-speed data loading during training, the project uses Protocol Buffers (Protobuf). The schema defined in `text-data.proto` manages the relationship between raw text and semantic tokens.

**Data Entity Mapping:**

```mermaid
classDiagram
    class TextData {
        string source
        string name
        Sentence sentences
    }
    class Sentence {
        string texts
        Semantics semantics
    }
    class Semantics {
        uint32 values
    }
    class text_data_stream {
        read_pb_stream(f)
        write_pb_stream(f, text_data)
        pack_pb_stream(text_data)
        split_pb_stream(f)
    }
    TextData *-- Sentence : "repeated sentences = 4"
    Sentence *-- Semantics : "repeated semantics = 3"
    text_data_stream ..> TextData : "manages serialization"
```

The `text_data_stream.py` module provides utility functions like `read_pb_stream` and `write_pb_stream` to handle these binary objects with a 4-byte size prefix, allowing for efficient streaming of dataset shards [fish_speech/datasets/protos/text_data_stream.py:6-26](). The underlying Python classes are generated by the Protobuf compiler [fish_speech/datasets/protos/text_data_pb2.py:21-23]().

Sources: [fish_speech/datasets/protos/text-data.proto:1-25](), [fish_speech/datasets/protos/text_data_pb2.py:1-35](), [fish_speech/datasets/protos/text_data_stream.py:1-37]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/docs.yml
- .gitignore
- .project-root
- docs/CNAME
- docs/stylesheets/extra.css
- fish_speech/models/dac/modded_dac.py
- fish_speech/models/text2semantic/inference.py
- fish_speech/utils/__init__.py
- fish_speech/utils/utils.py
- pyrightconfig.json

</details>



This document provides a technical overview of the Fish-Speech repository organization. It details the directory structure, the core model entities, and the data formats used for training and inference.

## Repository Organization

The repository is organized into core library code (`fish_speech/`) and external utilities/applications (`tools/`). The project uses a `.project-root` marker file to identify the base directory of the repository [[.project-root:1]]().

### Key Directories and Files

| Directory/File | Purpose | Technical Detail |
| :--- | :--- | :--- |
| `fish_speech/` | Core package | Contains model architectures (LLaMA-based Dual-AR), tokenizers, and sequence handling. |
| `tools/` | Executable scripts | Contains entry points for WebUI, API servers, and data processing utilities. |
| `checkpoints/` | Model Storage | (User-created/Gitignored) Directory for `.pth` or `.ckpt` model weights [[.gitignore:67]](). |
| `data/` | Dataset Storage | (User-created/Gitignored) Directory for processed training data and `.protos` shards [[.gitignore:65]](). |
| `references/` | Reference Audio | (User-created/Gitignored) Storage for audio samples used for voice cloning [[.gitignore:68]](). |
| `pyrightconfig.json` | Static Analysis | Configures Pyright to exclude `data/` and `filelists/` from type checking [[pyrightconfig.json:1-7]](). |
| `.project-root` | Path Discovery | Empty marker file used to locate the repository root programmatically [[.project-root:1]](). |

## Data Flow and Code Entities

The following diagram maps the relationship between inference scripts and the core model entities used to transform text into speech.

```mermaid
graph TD
    subgraph "Inference Entry Points"
        CLI["fish_speech/models/text2semantic/inference.py"]
        WebUI["tools/run_webui.py"]
    end

    subgraph "Core Entity Space (fish_speech/)"
        DualAR["models.text2semantic.llama.DualARTransformer"]
        Naive["models.text2semantic.llama.NaiveTransformer"]
        Tokenizer["tokenizer.FishTokenizer"]
        ContentSeq["content_sequence.ContentSequence"]
        Conv["conversation.Conversation"]
        KVCache["models.dac.modded_dac.KVCache"]
    end

    subgraph "Data Outputs"
        VQ_NPY["Semantic Tokens (.npy)"]
        Audio["Synthesized Audio (.wav)"]
    end

    CLI --> DualAR
    CLI --> Tokenizer
    WebUI --> CLI
    DualAR --> ContentSeq
    DualAR --> KVCache
    ContentSeq --> VQ_NPY
    VQ_NPY --> Audio
```
**Title**: Inference data flow and code entity associations.
**Sources**: [[fish_speech/models/text2semantic/inference.py:36-40]](), [[fish_speech/models/dac/modded_dac.py:65-96]](), [[fish_speech/models/text2semantic/inference.py:19-24]]()

## Model Architecture and Inference Logic

The system utilizes a Dual-Autoregressive architecture. The primary inference logic is encapsulated in `fish_speech/models/text2semantic/inference.py`.

### Key Implementation Details
- **Repetition Aware Sampling (RAS)**: To prevent loops in semantic token generation, the system uses a rolling window (`RAS_WIN_SIZE = 10`) and applies higher temperature sampling if a token repeats [[fish_speech/models/text2semantic/inference.py:49-52, 135-144]]().
- **Decoding Strategy**: The `decode_one_token_ar` function handles the multi-stage prediction where the "Slow AR" predicts the primary semantic token, followed by "Fast AR" predicting residual codebooks [[fish_speech/models/text2semantic/inference.py:96-182]]().
- **KV Cache Management**: The `KVCache` class in `modded_dac.py` manages `k_cache` and `v_cache` buffers, providing `update` and `clear_cache` methods to optimize sequence generation [[fish_speech/models/dac/modded_dac.py:65-96]]().
- **Optimization**: The project leverages `torch.compile` via `torch._inductor.config` to fuse kernels for significant speedups during inference [[fish_speech/models/text2semantic/inference.py:27-32]]().

## Data Formats and Gitignore Patterns

Fish-Speech handles various file types for audio processing and model training. The repository includes a comprehensive `.gitignore` to prevent data leakage into version control.

### Important File Types
- **.protos**: Sharded protobuf files containing serialized `TextData`. These are the primary format for large-scale training.
- **.npy / .npz**: NumPy files used for storing extracted VQ (Vector Quantized) tokens from audio [[.gitignore:84-85]]().
- **.lab**: Plain text transcription files used to label audio segments [[.gitignore:88]]().
- **.pth / .ckpt**: PyTorch model weights and Lightning checkpoints [[.gitignore:67]]().

### Gitignore Logic
The project explicitly ignores local data, results, and environment-specific files to maintain a clean repository:
- **Data/Models**: `data/`, `checkpoints/`, `results/`, and `filelists/` are excluded [[.gitignore:65-72]]().
- **Audio Assets**: Extensions such as `.wav`, `.mp3`, `.flac`, and `.m4a` are ignored to prevent binary bloat [[.gitignore:76-80]]().
- **Virtual Envs**: Support for `.venv`, `env/`, and `fishenv/` [[.gitignore:49-56]]().

```mermaid
graph LR
    subgraph "Repository Root"
        SRC["fish_speech/"]
        TOOLS["tools/"]
        ROOT_MARKER[".project-root"]
    end

    subgraph "Ignored by Git (.gitignore)"
        DATA["data/ (.protos, .npy)"]
        CKPT["checkpoints/ (.pth)"]
        ENV[".venv/"]
        LOGS["*.log"]
    end

    SRC -.->|Imports| TOOLS
    ROOT_MARKER -.->|Identifies| SRC
```
**Title**: Repository structure vs. Gitignored data entities.
**Sources**: [[.gitignore:65-100]](), [[.project-root:1]](), [[pyrightconfig.json:1-7]]()

## Utility Modules

The `fish_speech/utils/` directory contains helper functions for system-wide tasks:
- **RankedLogger**: A specialized logger for distributed training environments [[fish_speech/utils/__init__.py:5]]().
- **Rich Integration**: `rich_utils.py` provides `print_config_tree` for visualizing configurations and `enforce_tags` for metadata management [[fish_speech/utils/utils.py:11, 36-43]]().
- **Task Wrapper**: A decorator in `utils.py` that manages exception handling, wandb logging closure, and metric retrieval during training runs [[fish_speech/utils/utils.py:46-97]]().
- **Reproducibility**: `set_seed` ensures deterministic behavior across `random`, `numpy`, and `torch` (including CUDA/cuDNN) [[fish_speech/utils/utils.py:120-137]]().

**Sources**: [[fish_speech/utils/__init__.py:1-24]](), [[fish_speech/utils/utils.py:1-137]]()

---

# Page: CI/CD and GitHub Workflows

# CI/CD and GitHub Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/bug_report.yml
- .github/ISSUE_TEMPLATE/config.yml
- .github/ISSUE_TEMPLATE/feature_request.yml
- .github/workflows/build-docker-image.yml
- .github/workflows/docs.yml
- .github/workflows/stale.yml
- dockerfile.dev
- docs/CNAME
- docs/stylesheets/extra.css
- pyrightconfig.json

</details>



This page documents the automated pipelines and development infrastructure used by the Fish Speech project. The repository leverages GitHub Actions for continuous integration, automated Docker image distribution, documentation deployment, and community management through issue templates.

## Workflow Overview

The CI/CD infrastructure is divided into three primary functional areas: container image distribution, documentation hosting, and project management.

### System Workflow Diagram

The following diagram maps the GitHub Actions workflows to the project entities they manage.

```mermaid
graph TD
    subgraph "GitHub_Actions_Space"
        W_Docker[".github/workflows/build-docker-image.yml"]
        W_Docs[".github/workflows/docs.yml"]
        W_Stale[".github/workflows/stale.yml"]
    end

    subgraph "Code_&_Asset_Space"
        D_File["docker/Dockerfile"]
        D_Dev["dockerfile.dev"]
        M_Docs["docs/**"]
        M_Config["mkdocs.yml"]
        M_Reqs["docs/requirements.txt"]
    end

    subgraph "Distribution_Space"
        DH_Repo["Docker Hub: fishaudio/fish-speech"]
        GH_Pages["GitHub Pages: speech.fish.audio"]
    end

    W_Docker -- "triggers_on_tags/main" --> D_File
    W_Docker -- "pushes_to" --> DH_Repo
    W_Docs -- "triggers_on_docs_change" --> M_Docs
    W_Docs -- "uses" --> M_Reqs
    W_Docs -- "deploys_to" --> GH_Pages
    W_Stale -- "manages" --> GitHub_Issues["GitHub Issues/PRs"]
```

**Sources:** [.github/workflows/build-docker-image.yml:1-15](), [.github/workflows/docs.yml:1-9](), [.github/workflows/stale.yml:1-4](), [dockerfile.dev:1-4]()

---

## Docker Build Pipeline

The Docker build pipeline is designed to support multiple hardware backends (CUDA and CPU) and application roles (WebUI and API Server).

### Build Matrix and Targets
The workflow uses a `strategy/matrix` to generate four distinct image variations [.github/workflows/build-docker-image.yml:13-16]():
1.  **webui-cuda**: Gradio interface with NVIDIA GPU support.
2.  **webui-cpu**: Gradio interface for CPU/ARM environments.
3.  **server-cuda**: API server with NVIDIA GPU support.
4.  **server-cpu**: API server for CPU/ARM environments.

### Implementation Details
- **Runner**: Utilizes `ubuntu-latest-16c64g` for high-performance builds [.github/workflows/build-docker-image.yml:12]().
- **Versioning**: Tags are derived from Git refs. Pushes to `main` are tagged as `nightly`, while Git tags (e.g., `v*`) trigger versioned releases [.github/workflows/build-docker-image.yml:23-31]().
- **Multi-platform Support**: CPU builds are compiled for both `linux/amd64` and `linux/arm64`. CUDA builds are restricted to `linux/amd64` [.github/workflows/build-docker-image.yml:39-46]().
- **Build Arguments**: Pass `BACKEND` and `UV_EXTRA` (e.g., `cu126` for CUDA) to the Dockerfile to optimize dependency installation [.github/workflows/build-docker-image.yml:56-58]().
- **Optimizations**: Uses `zstd` compression (level 3) and `registry` caching to minimize build times and pull latency [.github/workflows/build-docker-image.yml:64-66]().

### Data Flow: Build to Registry

```mermaid
sequenceDiagram
    participant Git as "GitHub Repository"
    participant GHA as "GHA Runner (16c64g)"
    participant DX as "Docker Buildx"
    participant DH as "Docker Hub (fishaudio/fish-speech)"

    Git->>GHA: Push (main or v*)
    GHA->>GHA: Set version=nightly OR version=tag
    GHA->>DX: Build --target [webui|server]
    Note over DX: BACKEND=cuda/cpu
    Note over DX: UV_EXTRA=cu126/cpu
    DX->>DH: Push [target]-[backend]-[version]
    DX->>DH: Push [target]-[backend] (latest)
    GHA->>DH: Update README Description
```

**Sources:** [.github/workflows/build-docker-image.yml:48-79]()

---

## Documentation Deployment

The project documentation is hosted at `speech.fish.audio` and is updated automatically via MkDocs.

### Deployment Workflow
The `docs.yml` workflow triggers whenever files in `docs/` or the `mkdocs.yml` configuration are modified [.github/workflows/docs.yml:2-9]().
- **Environment**: Python 3.x with dependencies from `docs/requirements.txt` [.github/workflows/docs.yml:22-32]().
- **Caching**: Implements a weekly cache for `mkdocs-material` to speed up builds [.github/workflows/docs.yml:25-31]().
- **Custom Domain**: Configured via `docs/CNAME` to point to `speech.fish.audio` [docs/CNAME:1]().
- **Styling**: Custom CSS is applied via `docs/stylesheets/extra.css` to set a `max-width` of 1440px for the documentation grid [docs/stylesheets/extra.css:1-3]().
- **Deployment**: Uses `mkdocs gh-deploy --force` to push the rendered HTML to the `gh-pages` branch [.github/workflows/docs.yml:33]().

**Sources:** [.github/workflows/docs.yml:1-34](), [docs/CNAME:1](), [docs/stylesheets/extra.css:1-4]()

---

## Project Management and Maintenance

Automated tools manage the health of the repository and ensure high-quality community contributions.

### Automated Issue Management
The `stale.yml` workflow runs daily via a cron schedule to manage inactive issues and pull requests [.github/workflows/stale.yml:1-4]().
- **Stale Threshold**: Issues and PRs with no activity for 30 days are marked as "stale" [.github/workflows/stale.yml:15, 20]().
- **Closure**: Stale issues are closed after 14 days of further inactivity; PRs are closed after 30 days [.github/workflows/stale.yml:16, 21]().

### Structured Feedback
The project uses YAML issue templates to enforce quality and prevent blank issues [.github/ISSUE_TEMPLATE/config.yml:1]():
- **Bug Reports**: Requires a "Self Check" (documentation review, search existing issues) and environment details like OS and `torch` version [.github/ISSUE_TEMPLATE/bug_report.yml:8-41]().
- **Feature Requests**: Asks contributors to describe the specific challenge and the suggested solution [.github/ISSUE_TEMPLATE/feature_request.yml:22-40]().
- **Language Policy**: Strictly enforces English for all submissions to ensure maintainer accessibility [.github/ISSUE_TEMPLATE/bug_report.yml:19-21]().
- **Discussions**: Directs general help requests to GitHub Discussions via `contact_links` [.github/ISSUE_TEMPLATE/config.yml:2-6]().

**Sources:** [.github/workflows/stale.yml:1-26](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-64](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-65](), [.github/ISSUE_TEMPLATE/config.yml:1-6]()

---

## Development Environment (Docker)

For contributors, `dockerfile.dev` provides a standardized environment built on top of the production images.

### Key Development Tools
The development image adds a comprehensive toolchain to the base `ghcr.io/fishaudio/fish-speech` image [dockerfile.dev:1-4]():
- **Compilers & Build Tools**: `build-essential`, `cmake`, `protobuf-compiler` [dockerfile.dev:9, 19, 24]().
- **Audio/System Dependencies**: `libasound-dev`, `portaudio19-dev`, `libportaudio2`, `ffmpeg` [dockerfile.dev:10, 20-22]().
- **Utilities**: `git`, `curl`, `aria2`, `sudo` [dockerfile.dev:7-8, 15, 18]().
- **Shell Experience**: Installs `zsh` and `oh-my-zsh`, setting `zsh` as the default shell for a better interactive experience [dockerfile.dev:32-37]().
- **Static Analysis**: The project uses `pyright` for type checking, configured to exclude large `data` and `filelists` directories [pyrightconfig.json:1-6]().

**Sources:** [dockerfile.dev:1-38](), [pyrightconfig.json:1-7]()

---

# Page: Development Tools and Workflow

# Development Tools and Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .pre-commit-config.yaml
- .readthedocs.yaml
- fish_speech/datasets/protos/text-data.proto
- fish_speech/datasets/protos/text_data_pb2.py
- fish_speech/datasets/protos/text_data_stream.py
- fish_speech/utils/__init__.py
- fish_speech/utils/braceexpand.py
- fish_speech/utils/logger.py
- fish_speech/utils/logging_utils.py
- fish_speech/utils/rich_utils.py
- fish_speech/utils/utils.py

</details>



This document covers the development tools, code quality systems, and environment setup utilities used in the Fish Speech project. These tools ensure consistent code formatting, quality checks, and provide debugging utilities for developers working on the codebase.

## Pre-commit Hooks System

The project uses pre-commit hooks to automatically enforce code quality standards before commits are made to the repository. The configuration is defined in [.pre-commit-config.yaml:1-26]().

### Configured Pre-commit Tools

| Tool | Version | Purpose | Configuration |
|------|---------|---------|---------------|
| `isort` | 9.0.0a3 | Import statement sorting | `--profile=black` for compatibility [.pre-commit-config.yaml:9]() |
| `black` | 26.3.1 | Code formatting | Default settings [.pre-commit-config.yaml:11-14]() |
| `end-of-file-fixer` | v6.0.0 | Ensures files end with newline | Automatic fixing [.pre-commit-config.yaml:19]() |
| `check-yaml` | v6.0.0 | YAML syntax validation | Automatic validation [.pre-commit-config.yaml:20]() |
| `check-json` | v6.0.0 | JSON syntax validation | Automatic validation [.pre-commit-config.yaml:21]() |
| `mixed-line-ending` | v6.0.0 | Line ending normalization | `--fix=lf` for Unix line endings [.pre-commit-config.yaml:22-23]() |
| `check-added-large-files` | v6.0.0 | Large file detection | `--maxkb=5000` limit [.pre-commit-config.yaml:24-25]() |

### Pre-commit Workflow

```mermaid
graph TD
    A["Developer makes code changes"] --> B["git add files"]
    B --> C["git commit"]
    C --> D["Pre-commit hooks triggered"]
    
    D --> E["isort: Sort imports"]
    D --> F["black: Format code"]
    D --> G["File checks: YAML/JSON validation"]
    D --> H["Line ending normalization"]
    D --> I["Large file detection"]
    
    E --> J{"All hooks pass?"}
    F --> J
    G --> J
    H --> J
    I --> J
    
    J -->|Yes| K["Commit successful"]
    J -->|No| L["Commit blocked"]
    
    L --> M["Fix issues automatically where possible"]
    L --> N["Manual fixes required"]
    
    M --> O["Review changes"]
    N --> O
    O --> B
```

Sources: [.pre-commit-config.yaml:1-26]()

## Logging System

The project implements a robust logging architecture designed for distributed environments. The core of this system is the `RankedLogger`, which wraps standard Python logging to handle multi-GPU scenarios.

### RankedLogger Implementation
The `RankedLogger` class in [fish_speech/utils/logger.py:7-56]() extends `logging.LoggerAdapter`. It prefixes messages with the process rank and can be configured to suppress output from non-zero ranks to prevent console clutter during training.

- **Initialization**: Takes a `name` and a `rank_zero_only` boolean [fish_speech/utils/logger.py:10-25]().
- **Log Routing**: In the `log` method, it checks `current_rank` via `rank_zero_only.rank` [fish_speech/utils/logger.py:42-45]().
- **Message Prefixing**: Uses `rank_prefixed_message` to add rank info to the log string [fish_speech/utils/logger.py:47]().

### Hyperparameter Logging
The `log_hyperparameters` function in [fish_speech/utils/logging_utils.py:7-49]() integrates with PyTorch Lightning to record experiment metadata:
- **Model Stats**: Calculates total, trainable, and non-trainable parameters [fish_speech/utils/logging_utils.py:27-33]().
- **Config Capture**: Extracts `data`, `model`, and `trainer` configurations from the Hydra `cfg` object [fish_speech/utils/logging_utils.py:24-36]().

### Logging Data Flow

```mermaid
graph TD
    subgraph "Logging Logic"
        A["RankedLogger.log()"] --> B["rank_prefixed_message()"]
        B --> C{"rank_zero_only?"}
        C -- "True" --> D["Log only if Rank == 0"]
        C -- "False" --> E["Log on all Ranks"]
    end

    subgraph "Metadata Capture"
        F["log_hyperparameters()"] --> G["Calculate p.numel()"]
        G --> H["Extract Hydra cfg"]
        H --> I["logger.log_hyperparams()"]
    end

    D --> J["Console/File Output"]
    E --> J
    I --> J
```

Sources: [fish_speech/utils/logger.py:7-56](), [fish_speech/utils/logging_utils.py:7-49]()

## Utility Modules

The project includes several specialized utility modules to handle configuration, environment management, and data expansion.

### Rich Development Utilities
The `fish_speech.utils.rich_utils` module provides visual tools for managing complex configurations and experiment metadata:
- **Configuration Tree Visualization**: `print_config_tree` [fish_speech/utils/rich_utils.py:16-79]() uses the `rich` library to render Hydra configurations with syntax highlighting [fish_speech/utils/rich_utils.py:70]().
- **Tag Enforcement**: `enforce_tags` [fish_speech/utils/rich_utils.py:82-101]() validates that every run has associated tags, prompting the user if they are missing [fish_speech/utils/rich_utils.py:90]().

### Core Utilities and Wrappers
The `fish_speech.utils.utils` module contains essential task management logic:
- **`extras`**: Applies optional utilities like ignoring warnings or printing config trees before a task starts [fish_speech/utils/utils.py:16-44]().
- **`task_wrapper`**: A decorator that manages failure behavior, ensuring loggers (like `wandb`) are closed even if an exception occurs [fish_speech/utils/utils.py:46-97]().
- **`set_seed`**: Ensures reproducibility by setting seeds for `random`, `numpy`, and `torch` (including CUDA/cuDNN) [fish_speech/utils/utils.py:120-137]().

### Specialized Helpers
- **`braceexpand`**: Implements Bash-style brace expansion for patterns (e.g., `item{1..3}`), useful for handling file lists and dataset paths [fish_speech/utils/braceexpand.py:26-102]().
- **`instantiators`**: Contains `instantiate_callbacks` and `instantiate_loggers` for dynamic Hydra-based object creation [fish_speech/utils/__init__.py:4]().
- **`autocast_exclude_mps`**: Context manager for handling mixed precision across different hardware backends [fish_speech/utils/__init__.py:2]().

Sources: [fish_speech/utils/utils.py:1-137](), [fish_speech/utils/rich_utils.py:1-101](), [fish_speech/utils/braceexpand.py:1-218](), [fish_speech/utils/__init__.py:1-24]()

## Protobuf Data Workflow

Fish Speech uses Protocol Buffers (Protobuf) for efficient data serialization, particularly for semantic tokens and text data.

### Schema Definition
The data structure is defined in [fish_speech/datasets/protos/text-data.proto:1-24]():
- `Semantics`: Holds a repeated list of `uint32` values [fish_speech/datasets/protos/text-data.proto:5-7]().
- `Sentence`: Combines text strings with their corresponding semantic tokens [fish_speech/datasets/protos/text-data.proto:9-12]().
- `TextData` / `SampledData`: Top-level containers for datasets [fish_speech/datasets/protos/text-data.proto:14-24]().

### Stream Handling
The `fish_speech.datasets.protos.text_data_stream` module provides utilities for reading and writing these records in a streaming fashion:
- **`read_pb_stream`**: Reads a 4-byte size header followed by the Protobuf payload [fish_speech/datasets/protos/text_data_stream.py:6-15]().
- **`write_pb_stream`**: Serializes `TextData` and prepends the length header [fish_speech/datasets/protos/text_data_stream.py:18-21]().
- **`split_pb_stream`**: Allows iterating through a file stream to yield raw byte buffers of individual messages [fish_speech/datasets/protos/text_data_stream.py:29-37]().

### Data Entity Mapping

```mermaid
graph LR
    subgraph "Protobuf Schema (text-data.proto)"
        P1["message Semantics"]
        P2["message Sentence"]
        P3["message TextData"]
    end

    subgraph "Python Logic (text_data_stream.py)"
        L1["read_pb_stream()"]
        L2["write_pb_stream()"]
        L3["pack_pb_stream()"]
    end

    subgraph "Generated Code (text_data_pb2.py)"
        G1["class TextData"]
        G2["class Sentence"]
    end

    P3 -- "generates" --> G1
    P2 -- "generates" --> G2
    G1 -- "used by" --> L1
    G1 -- "used by" --> L2
```

Sources: [fish_speech/datasets/protos/text-data.proto:1-24](), [fish_speech/datasets/protos/text_data_stream.py:1-37](), [fish_speech/datasets/protos/text_data_pb2.py:1-35]()

## Documentation and CI/CD

### ReadTheDocs Configuration
The project uses MkDocs for documentation, hosted on ReadTheDocs. The environment is configured in [.readthedocs.yaml:1-20]():
- **Environment**: Ubuntu 22.04 with Python 3.12 [.readthedocs.yaml:9-11]().
- **Tooling**: Uses the `mkdocs` tool with `mkdocs.yml` configuration [.readthedocs.yaml:13-14]().
- **Requirements**: Installs dependencies from `docs/requirements.txt` [.readthedocs.yaml:19]().

### Contributing Guidelines
Contributors are expected to follow the established project workflow:
1.  **Code Quality**: Ensure all pre-commit hooks pass, which includes `isort` and `black` checks [.pre-commit-config.yaml:1-26]().
2.  **Logging**: Use `RankedLogger` for any new logging statements to maintain multi-GPU compatibility [fish_speech/utils/logger.py:7-15]().
3.  **Reproducibility**: Utilize `set_seed` for any components involving randomness [fish_speech/utils/utils.py:120]().

Sources: [.readthedocs.yaml:1-20](), [.pre-commit-config.yaml:1-26](), [fish_speech/utils/logger.py:7-15](), [fish_speech/utils/utils.py:120-137]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- API_FLAGS.txt
- README.md
- docs/en/index.md
- fish_speech/content_sequence.py
- fish_speech/conversation.py
- fish_speech/inference_engine/__init__.py
- fish_speech/inference_engine/vq_manager.py
- fish_speech/models/dac/inference.py
- fish_speech/models/dac/modded_dac.py
- fish_speech/models/text2semantic/inference.py
- fish_speech/models/text2semantic/lit_module.py
- fish_speech/models/text2semantic/llama.py
- fish_speech/text/clean.py
- fish_speech/tokenizer.py
- fish_speech/train.py
- fish_speech/utils/file.py
- tools/llama/build_dataset.py
- tools/vqgan/create_train_split.py
- tools/vqgan/extract_vq.py
- tools/webui/__init__.py

</details>



This glossary defines technical terms, architectural concepts, and domain-specific jargon used throughout the Fish Speech codebase. It serves as a reference for onboarding engineers to understand the underlying speech synthesis theory and its implementation.

## Architectural Concepts

### Dual-AR (Dual-Autoregressive)
The core architecture of Fish Speech S2. It decomposes the speech generation task into two hierarchical stages: a "Slow" stage for temporal semantics and a "Fast" stage for acoustic refinement [README.md:111-118]().

*   **Slow AR**: A large-scale (4B parameters) decoder-only Transformer that operates along the time axis. It predicts the primary semantic codebook (the first layer of the RVQ) [fish_speech/models/text2semantic/llama.py:115-116]().
*   **Fast AR**: A smaller Transformer (400M parameters) that generates the remaining residual codebooks for each time step predicted by the Slow AR. It reconstructs fine-grained acoustic details [fish_speech/models/text2semantic/llama.py:156-168]().

### RVQ (Residual Vector Quantization)
A quantization method used in the audio codec where an audio signal is represented by multiple layers (codebooks) of tokens. Each successive layer quantizes the residual error of the previous layers. Fish Speech typically uses 10 codebooks [fish_speech/models/text2semantic/llama.py:48-49]().

### GRPO (Group Relative Policy Optimization)
A reinforcement learning algorithm used for post-training alignment. It uses a group of samples to provide reward signals (semantic accuracy, instruction following, timbre similarity) without requiring a separate critic model, eliminating distribution mismatch [README.md:120-124]().

### DAC & modded_dac
**DAC (Descript Audio Codec)** is the underlying high-fidelity universal audio codec. The codebase uses a **modded_dac**, which is a modified version of the DAC architecture tailored for the Dual-AR workflow, often referred to in configurations as `modded_dac_vq` [tools/vqgan/extract_vq.py:58-60]().

### VQGAN
The generative adversarial network component used in the codec training to ensure high-fidelity audio reconstruction. In this codebase, it refers to the quantization process and related training logic for the audio tokenizer [tools/vqgan/extract_vq.py:23-25]().

## Data & Tokenization

### Semantic Tokens vs. Acoustic Tokens
*   **Semantic Tokens**: The tokens predicted by the Slow AR (usually the 1st codebook). They represent the linguistic and prosodic backbone of the speech [fish_speech/models/text2semantic/lit_module.py:134-137]().
*   **Acoustic Tokens**: The full set of tokens across all RVQ layers (codebooks) that contain the information needed for high-fidelity audio reconstruction [fish_speech/models/text2semantic/llama.py:49-49]().

### FishTokenizer
A custom tokenizer used to handle multimodal inputs, including text, special tokens, and VQ tokens [fish_speech/tokenizer.py:1-20]().

### TextPart & VQPart & AudioPart
Data structures within `ContentSequence` used to represent a mixed sequence of natural language and audio tokens for multimodal modeling [fish_speech/content_sequence.py:1-25]().

### Special Tokens
*   **IM_START / IM_END**: Control tokens used to wrap different parts of a conversation or multimodal sequence [fish_speech/tokenizer.py:24-24]().
*   **Speaker Tokens**: Tokens used to identify and switch between different speakers in a single generation session [README.md:80-80]().

### File Types
*   **.lab**: Text transcription files associated with audio [tools/llama/build_dataset.py:88-88]().
*   **.npy**: Numpy binary files used to store pre-computed VQ tokens or semantic codes [tools/vqgan/extract_vq.py:137-138]().
*   **.protos**: Protobuf shards used for efficient data loading during large-scale training [tools/llama/build_dataset.py:149-150]().

## Inference & Optimization

### KV Cache
A memory optimization that stores Key and Value tensors of previous tokens during autoregressive generation to avoid redundant computations [fish_speech/models/text2semantic/llama.py:196-205]().

### RoPE (Rotary Positional Embedding)
A method for encoding positional information in Transformers that allows for better extrapolation to longer sequences [fish_speech/models/text2semantic/llama.py:38-38]().

### SDPA (Scaled Dot-Product Attention)
The optimized attention implementation used in the Transformer blocks, often utilized with `sdpa_kernel` contexts for performance [fish_speech/models/text2semantic/llama.py:15-15]().

### SGLang / vLLM-Omni
Specialized high-performance inference engines. Fish Speech S2 Pro integrates with these to provide production-grade features like continuous batching and RadixAttention [README.md:62-67]().

### RAS (Repetition Aware Sampling)
A sampling strategy used during inference to prevent the model from getting stuck in repetitive loops by adjusting temperature and top-p when a token is repeated within a specific window [fish_speech/models/text2semantic/inference.py:49-52]().

### Metrics
*   **TTFA (Time To First Audio)**: The latency between a request and the first chunk of generated audio.
*   **RTF (Real-Time Factor)**: The ratio of processing time to the duration of the generated audio.

## System Components

### TTSInferenceEngine
The high-level class that orchestrates the entire synthesis pipeline, from text processing to audio generation [fish_speech/inference_engine/__init__.py:1-20]().

### ModelManager
A service-level component that manages loading, unloading, and switching between different model checkpoints in the API server [fish_speech/inference_engine/__init__.py:1-20]().

### ServeTTSRequest
A Pydantic schema defining the expected input for the TTS API, including text, references, and generation parameters [fish_speech/inference_engine/__init__.py:1-20]().

## System Data Flow Diagrams

### Data Flow: Text to Audio (Inference)
The following diagram illustrates how a request moves from the API through the Dual-AR architecture to final audio output.

```mermaid
graph TD
    Request["ServeTTSRequest (fish_speech/inference_engine)"] --> Tokenizer["FishTokenizer (fish_speech/tokenizer.py)"]
    Tokenizer --> ContentSeq["ContentSequence (fish_speech/content_sequence.py)"]
    
    subgraph "Dual-AR Engine (fish_speech/models/text2semantic/inference.py)"
        ContentSeq --> SlowAR["Slow AR: NaiveTransformer (fish_speech/models/text2semantic/llama.py)"]
        SlowAR --> SemTokens["Semantic Tokens (1st Codebook)"]
        SemTokens --> FastAR["Fast AR: DualARTransformer (fish_speech/models/text2semantic/llama.py)"]
        FastAR --> FullVQ["Full RVQ Layers (10 Codebooks)"]
    end
    
    FullVQ --> Decoder["DAC Decoder (fish_speech/models/dac/inference.py)"]
    Decoder --> Audio["Final Audio Output (.wav/.mp3)"]
```
*Sources: [fish_speech/tokenizer.py:1-30](), [fish_speech/models/text2semantic/inference.py:184-222](), [fish_speech/models/dac/inference.py:1-40]()*

### System Component Mapping
This diagram bridges logical concepts to the specific classes and file paths in the codebase.

```mermaid
graph LR
    subgraph "Logic Space"
        Concept_AR["Dual-AR Architecture"]
        Concept_Codec["Audio Compression"]
        Concept_Optimization["Inference Speed"]
    end

    subgraph "Code Entity Space"
        Concept_AR --- Class_LLAMA["DualARModelArgs (fish_speech/models/text2semantic/llama.py)"]
        Concept_AR --- Class_Lit["TextToSemantic (fish_speech/models/text2semantic/lit_module.py)"]
        
        Concept_Codec --- Class_DAC["Snake1d (fish_speech/models/dac/modded_dac.py)"]
        Concept_Codec --- Script_Inf["inference.py (fish_speech/models/dac/inference.py)"]
        
        Concept_Optimization --- Class_KV["KVCache (fish_speech/models/text2semantic/llama.py)"]
        Concept_Optimization --- Tool_Compile["torch.compile (fish_speech/models/text2semantic/inference.py)"]
    end
```
*Sources: [fish_speech/models/text2semantic/llama.py:156-168](), [fish_speech/models/text2semantic/lit_module.py:16-30](), [fish_speech/models/text2semantic/inference.py:27-32]()*

## Language Support

### Tier 1 / Tier 2 Languages
*   **Tier 1**: High-fidelity support with extensive data (Chinese, English, Japanese).
*   **Tier 2**: Strong support with moderate data (Korean, Spanish, Portuguese, Arabic, Russian, French, German).

### Paralinguistics
The system's ability to generate non-speech sounds and emotional cues (e.g., `[laugh]`, `[sigh]`, `[whisper]`) via inline natural language tags [README.md:113-117]().

### Model Names
*   **fish_qwen3_omni**: A specific model type key used to map Qwen3-based multimodal configurations to the Dual-AR architecture [fish_speech/models/text2semantic/llama.py:90-91]().
*   **openaudio-s1-mini**: A compact codec checkpoint used for efficient audio tokenization [tools/vqgan/extract_vq.py:60-60]().

*Sources: [README.md:75-124](), [fish_speech/models/text2semantic/llama.py:85-143](), [fish_speech/tokenizer.py:1-30](), [fish_speech/models/text2semantic/inference.py:1-222](), [tools/vqgan/extract_vq.py:58-86]()*