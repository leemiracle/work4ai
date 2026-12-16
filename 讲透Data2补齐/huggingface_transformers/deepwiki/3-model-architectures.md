<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/transformers · page 3 Model Architectures · fetched 2026-11-22 -->

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page surveys the main model-family categories in `transformers/models/` and links to child pages for implementation details. The examples below illustrate how model-specific components—such as normalization, rotary embeddings, attention, and MLPs—appear in code; they are not a complete inventory of the repository. [src/transformers/models/llama/modeling_llama.py:51-66]()

Sources: [src/transformers/models/llama/modeling_llama.py:51-66]()

---

### Architectural Taxonomy

Model families can be grouped by sequence architecture and modality. Within the provided implementations, Llama, Mistral, Gemma, and Qwen2 expose decoder-model components, while Mixtral and Qwen2-MoE include explicit expert-routing components. The family pages cover additional architectures and variants. [src/transformers/models/llama/modeling_llama.py:51-66]()[src/transformers/models/mistral/modeling_mistral.py:34-47]()[src/transformers/models/mixtral/modeling_mixtral.py:55-129]()[src/transformers/models/qwen2_moe/modeling_qwen2_moe.py:54-69]()

Sources: [src/transformers/models/llama/modeling_llama.py:51-66](), [src/transformers/models/mistral/modeling_mistral.py:34-47](), [src/transformers/models/mixtral/modeling_mixtral.py:55-129](), [src/transformers/models/qwen2_moe/modeling_qwen2_moe.py:54-69]()

---

#### 3.1 Decoder-Only Language Models (LLMs)

Decoder-only models form the autoregressive language-modeling family. The available implementations show recurring components across model-specific files: Llama defines `LlamaRMSNorm` and `LlamaRotaryEmbedding`; Mistral defines `MistralMLP` and `apply_rotary_pos_emb`; Gemma defines `GemmaRMSNorm` and `GemmaMLP`; Qwen2 defines `Qwen2MLP` and `Qwen2RotaryEmbedding`. [src/transformers/models/llama/modeling_llama.py:51-116]()[src/transformers/models/mistral/modeling_mistral.py:34-80]()[src/transformers/models/gemma/modeling_gemma.py:63-97]()[src/transformers/models/qwen2/modeling_qwen2.py:34-94]()

The child page covers Llama, Mistral, Gemma, Qwen2/3, Phi, Cohere, StableLM, Starcoder2, OLMo, Falcon, GPT-2, GPT-NeoX, and shared components such as RMSNorm, RoPE, GQA, and SwiGLU. For details, see [Decoder-Only Language Models (LLMs)](#3.1).

Sources: [src/transformers/models/llama/modeling_llama.py:51-116](), [src/transformers/models/mistral/modeling_mistral.py:34-92](), [src/transformers/models/gemma/modeling_gemma.py:63-97](), [src/transformers/models/qwen2/modeling_qwen2.py:34-94]()

---

#### 3.2 Mixture-of-Experts (MoE) Models

MoE implementations add routing and expert components to model architectures. In Mixtral, `MixtralTopKRouter` selects experts and `MixtralSparseMoeBlock` passes token states and routing outputs to `MixtralExperts`. [src/transformers/models/mixtral/modeling_mixtral.py:55-129]() Qwen2-MoE also provides a model-specific normalization layer, `Qwen2MoeRMSNorm`. [src/transformers/models/qwen2_moe/modeling_qwen2_moe.py:54-69]()

The child page surveys Mixtral, Qwen MoE, DeepSeek, GPT-OSS, Llama4, DBRX, and other MoE families, including routing, expert stacking, auxiliary loss, and expert parallelism. For details, see [Mixture-of-Experts (MoE) Models](#3.2).

Sources: [src/transformers/models/mixtral/modeling_mixtral.py:55-129](), [src/transformers/models/qwen2_moe/modeling_qwen2_moe.py:54-69]()

---

#### 3.3 State Space & Hybrid Models

State-space and hybrid families provide alternatives to architectures built solely from attention layers. The child page covers Mamba, Mamba2, Jamba, Bamba, FalconMamba/H1, Zamba, GraniteMoEHybrid, NemotronH, Qwen3-Next, LFM2, xLSTM, and RWKV, focusing on recurrence and hybrid layer patterns.

For details, see [State Space & Hybrid Models](#3.3).

Sources: [src/transformers/models/llama/modeling_llama.py:19-45]()

---

#### 3.4 Encoder-Decoder & Sequence-to-Sequence Models

Encoder-decoder families support sequence-to-sequence tasks. The child page covers T5, BART, mBART, Marian, Pegasus, M2M-100, NLLB, SwitchTransformers, LongT5, UDOP, and T5Gemma, with emphasis on cross-attention and generation.

For details, see [Encoder-Decoder & Sequence-to-Sequence Models](#3.4).

Sources: [src/transformers/models/llama/modeling_llama.py:24-45]()

---

#### 3.5 Encoder-Only & Embedding Models

Encoder-only and embedding families cover bidirectional text encoders, protein models, and retrieval-oriented representations. The child page includes BERT-family models, ModernBERT and its decoder variant, ESM, retrieval and embedding models, and timm wrappers.

For details, see [Encoder-Only & Embedding Models](#3.5).

Sources: [src/transformers/models/llama/modeling_llama.py:24-45]()

---

#### 3.6 Vision Backbones & Object Detection

Vision backbones and detection families cover image representation, detection, and segmentation. The child page includes ViT, DINOv2/v3, SigLIP, CLIP, DETR-family models, RT-DETR, D-FINE, Mask2Former, SAM, Grounding DINO, and OWL-ViT.

For details, see [Vision Backbones & Object Detection](#3.6).

Sources: [src/transformers/models/llama/modeling_llama.py:24-45]()

---

#### 3.7 Vision-Language Models

Vision-language families combine image and text inputs. The child page covers LLaVA, PaliGemma, BLIP, InstructBLIP, Idefics, SmolVLM, InternVL, Qwen2-VL/Qwen3-VL, GLM-4V, Janus, and Gemma3, including image-token expansion, projectors, and fusion.

For details, see [Vision-Language Models](#3.7).

Sources: [src/transformers/models/llama/modeling_llama.py:24-45]()

---

#### 3.8 Audio & Speech Models

Audio and speech families span recognition, speech generation, and audio codecs. The child page covers Whisper, Wav2Vec2, HuBERT, WavLM, SeamlessM4T, Parakeet, Voxtral, SpeechT5, Bark, VITS, EnCodec, DAC, Mimi, NeuCodec, and XCodec2.

For details, see [Audio & Speech Models](#3.8).

Sources: [src/transformers/models/llama/modeling_llama.py:24-45]()

---

#### 3.9 Multimodal Omni & Specialized Models

This category groups architectures that combine modalities or use specialized objectives. The child page covers Qwen2.5/3-Omni, MusicGen, RAG, Qwen2-Audio, Kosmos-2.5, recurrent Gemma, diffusion-based language models, and related architectures.

For details, see [Multimodal Omni & Specialized Models](#3.9).

Sources: [src/transformers/models/llama/modeling_llama.py:24-45]()

---

### Architecture Mapping: Natural Language to Code Entities

The diagrams connect architecture terms to concrete code symbols. They use representative implementations shown in the source excerpts; consult the family pages for broader coverage.

Sources: [src/transformers/models/llama/modeling_llama.py:51-149](), [src/transformers/models/mistral/modeling_mistral.py:34-117](), [src/transformers/models/mixtral/modeling_mixtral.py:55-129]()

---

### Decoder-Only LLM Components: Concept to Code

```mermaid
graph TD
    subgraph "Natural Language Space"
        Prompt["Input token states"]
        Position["Position information"]
        Norm["Normalization"]
        Attention["Causal attention"]
        FeedForward["Feed-forward transformation"]
    end

    subgraph "Code Entity Space"
        LlamaNorm["LlamaRMSNorm"]
        LlamaRoPE["LlamaRotaryEmbedding"]
        LlamaApplyRoPE["apply_rotary_pos_emb"]
        MistralRepeatKV["repeat_kv"]
        MistralMLP["MistralMLP"]
    end

    Prompt --> LlamaNorm
    Position --> LlamaRoPE
    LlamaRoPE --> LlamaApplyRoPE
    LlamaApplyRoPE --> MistralRepeatKV
    Norm --> LlamaNorm
    Attention --> LlamaApplyRoPE
    Attention --> MistralRepeatKV
    FeedForward --> MistralMLP
```

Sources: [src/transformers/models/llama/modeling_llama.py:51-149](), [src/transformers/models/mistral/modeling_mistral.py:34-117]()

---

### MoE Routing: Concept to Code

```mermaid
graph TD
    subgraph "Natural Language Space"
        States["Token hidden states"]
        Selection["Top-k expert selection"]
        Experts["Selected expert transformations"]
        Combined["Weighted expert outputs"]
    end

    subgraph "Code Entity Space"
        Router["MixtralTopKRouter"]
        Block["MixtralSparseMoeBlock"]
        ExpertWeights["MixtralExperts"]
        Output["final_hidden_states"]
    end

    States --> Block
    Block --> Router
    Router --> ExpertWeights
    ExpertWeights --> Output
    Selection --> Router
    Experts --> ExpertWeights
    Combined --> Output
```

Sources: [src/transformers/models/mixtral/modeling_mixtral.py:55-129]()

---

### Summary Table: Model Families Overview

| Model family | Representative code entities | Architectural scope | Child page |
|---|---|---|---|
| Decoder-only LLMs | `LlamaRMSNorm`, `LlamaRotaryEmbedding`, `MistralMLP`, `GemmaMLP` [src/transformers/models/llama/modeling_llama.py:51-116]()[src/transformers/models/mistral/modeling_mistral.py:34-80]()[src/transformers/models/gemma/modeling_gemma.py:63-97]() | Autoregressive language models and their shared components | [Decoder-Only Language Models (LLMs)](#3.1) |
| Mixture-of-Experts | `MixtralTopKRouter`, `MixtralSparseMoeBlock`, `MixtralExperts` [src/transformers/models/mixtral/modeling_mixtral.py:55-129]() | Token routing and expert transformations | [Mixture-of-Experts (MoE) Models](#3.2) |
| State Space & Hybrid | See child page | SSM recurrence and hybrid layer patterns | [State Space & Hybrid Models](#3.3) |
| Encoder-Decoder & Seq2Seq | See child page | Sequence-to-sequence architectures | [Encoder-Decoder & Sequence-to-Sequence Models](#3.4) |
| Encoder-Only & Embedding | See child page | Encoders, embeddings, and retrieval models | [Encoder-Only & Embedding Models](#3.5) |
| Vision Backbones & Object Detection | See child page | Vision representation, detection, and segmentation | [Vision Backbones & Object Detection](#3.6) |
| Vision-Language | See child page | Image and text input, projection, and fusion | [Vision-Language Models](#3.7) |
| Audio & Speech | See child page | Speech recognition, generation, and codecs | [Audio & Speech Models](#3.8) |
| Multimodal Omni & Specialized | See child page | Multiple modalities and specialized objectives | [Multimodal Omni & Specialized Models](#3.9) |

Sources: [src/transformers/models/llama/modeling_llama.py:51-116](), [src/transformers/models/mistral/modeling_mistral.py:34-80](), [src/transformers/models/gemma/modeling_gemma.py:63-97](), [src/transformers/models/mixtral/modeling_mixtral.py:55-129]()

---

### Sources

- [src/transformers/models/llama/modeling_llama.py:51-149]()
- [src/transformers/models/mistral/modeling_mistral.py:34-117]()
- [src/transformers/models/gemma/modeling_gemma.py:63-97]()
- [src/transformers/models/qwen2/modeling_qwen2.py:34-94]()
- [src/transformers/models/mixtral/modeling_mixtral.py:55-129]()
- [src/transformers/models/qwen2_moe/modeling_qwen2_moe.py:54-69]()
- [src/transformers/models/cohere/modeling_cohere.py:50-139]()
- [src/transformers/models/phi/modeling_phi.py:32-111]()
- [src/transformers/models/phi3/modeling_phi3.py:48-112]()
- [src/transformers/models/starcoder2/modeling_starcoder2.py:52-99]()
- [src/transformers/models/olmo/modeling_olmo.py:48-75]()
- [src/transformers/models/persimmon/modeling_persimmon.py:55-136]()

---

