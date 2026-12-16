<!-- source: DeepWiki mcp.deepwiki.com · repo Comfy-Org/ComfyUI · page 9 Text and Vision Encoders · fetched 2026-11-19 -->

# Text and Vision Encoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/sd1_clip.py](comfy/sd1_clip.py)
- [comfy/sdxl_clip.py](comfy/sdxl_clip.py)
- [comfy/text_encoders/aura_t5.py](comfy/text_encoders/aura_t5.py)
- [comfy/text_encoders/hidream.py](comfy/text_encoders/hidream.py)
- [comfy/text_encoders/hunyuan_video.py](comfy/text_encoders/hunyuan_video.py)
- [comfy/text_encoders/hydit.py](comfy/text_encoders/hydit.py)
- [comfy/text_encoders/sa_t5.py](comfy/text_encoders/sa_t5.py)
- [comfy/text_encoders/sd2_clip.py](comfy/text_encoders/sd2_clip.py)
- [comfy/text_encoders/sd3_clip.py](comfy/text_encoders/sd3_clip.py)
- [comfy/text_encoders/spiece_tokenizer.py](comfy/text_encoders/spiece_tokenizer.py)

</details>



## Purpose and scope

ComfyUI’s text-encoding implementations turn tokenized prompts into model-specific embeddings and related outputs used for conditioning. This page gives an overview of the encoder families and how they fit together; it does not document individual architectures or tokenization behavior in depth. For details, see [Text Encoder Architectures](#9.1), [Tokenization System](#9.2), and [Multi-Encoder Integration](#9.3). [comfy/sd1_clip.py:27-79]()

Sources: [comfy/sd1_clip.py:27-79]()

## High-level architecture

The shared `SDClipModel` base wraps transformer text models, while `ClipTokenWeightEncoder` provides a common path for encoding token-weight pairs. Model-specific wrappers configure that base for different architectures and outputs. Multi-encoder wrappers tokenize and encode the same prompt through multiple components, then combine or expose their outputs for conditioning. [comfy/sd1_clip.py:27-45](), [comfy/sd1_clip.py:81-91](), [comfy/sdxl_clip.py:41-62](), [comfy/text_encoders/sd3_clip.py:60-84]()

**Diagram: Shared encoder components and representative wrappers**

```mermaid
graph LR
    Prompt["Prompt text"] --> Tokenizers["Model-specific tokenizers"]
    Tokenizers --> WeightedTokens["Token-weight pairs"]
    WeightedTokens --> EncoderBase["SDClipModel"]
    EncoderBase --> SingleOutput["Encoder output"]
    WeightedTokens --> SDXLModel["SDXLClipModel"]
    WeightedTokens --> SD3Model["SD3ClipModel"]
    WeightedTokens --> HiDreamModel["HiDreamTEModel"]
    WeightedTokens --> HunyuanModel["HunyuanVideoClipModel"]
    SDXLModel --> CombinedOutput["Combined conditioning outputs"]
    SD3Model --> CombinedOutput
    HiDreamModel --> CombinedOutput
    HunyuanModel --> CombinedOutput
```

Sources: [comfy/sd1_clip.py:27-45](), [comfy/sd1_clip.py:81-91](), [comfy/sdxl_clip.py:41-62](), [comfy/text_encoders/sd3_clip.py:60-84](), [comfy/text_encoders/hidream.py:33-65](), [comfy/text_encoders/hunyuan_video.py:87-107]()

## Encoder families and model-specific combinations

ComfyUI includes CLIP-derived implementations and wrappers for T5, Llama, and BERT-based encoders. Some model families combine several encoders: SDXL combines CLIP-L and CLIP-G outputs; SD3 can combine CLIP-L, CLIP-G, and T5-XXL; HiDream provides optional CLIP-L, CLIP-G, T5-XXL, and Llama components. For architecture-specific details, see [Text Encoder Architectures](#9.1). [comfy/sdxl_clip.py:41-62](), [comfy/text_encoders/sd3_clip.py:60-84](), [comfy/text_encoders/hidream.py:33-65](), [comfy/text_encoders/hydit.py:9-25]()

| Example family | Encoder components shown in code | Implementation |
|---|---|---|
| SDXL | CLIP-L and CLIP-G | `SDXLClipModel` [comfy/sdxl_clip.py:41-62]() |
| SD3 | Optional CLIP-L, CLIP-G, and T5-XXL | `SD3ClipModel` [comfy/text_encoders/sd3_clip.py:60-84]() |
| Hunyuan Video | CLIP-L and Llama | `HunyuanVideoClipModel` [comfy/text_encoders/hunyuan_video.py:87-107]() |
| HiDream | Optional CLIP-L, CLIP-G, T5-XXL, and Llama | `HiDreamTEModel` [comfy/text_encoders/hidream.py:33-65]() |
| HyDiT | BERT-based encoder and MT5-XL | `HyditModel` [comfy/text_encoders/hydit.py:54-67]() |

Sources: [comfy/sdxl_clip.py:41-62](), [comfy/text_encoders/sd3_clip.py:60-84](), [comfy/text_encoders/hunyuan_video.py:87-107](), [comfy/text_encoders/hidream.py:33-65](), [comfy/text_encoders/hydit.py:54-67]()

## Tokenization and weighted prompting

Tokenizers produce model-specific token-weight pairs that are passed to encoder wrappers. The shared weighted-encoding path applies non-default weights relative to an empty-text embedding baseline. Some model tokenizers also assemble multiple token streams: for example, `SD3Tokenizer` returns streams for CLIP-L, CLIP-G, and T5-XXL, while `HiDreamTokenizer` returns streams for four encoder components. For details, see [Tokenization System](#9.2). [comfy/sd1_clip.py:27-79](), [comfy/text_encoders/sd3_clip.py:41-55](), [comfy/text_encoders/hidream.py:10-24]()

Sources: [comfy/sd1_clip.py:27-79](), [comfy/text_encoders/sd3_clip.py:41-55](), [comfy/text_encoders/hidream.py:10-24]()

## Text and image inputs in multimodal encoding

The encoding interfaces are not limited to plain text: `HunyuanVideoTokenizer.tokenize_with_weights` accepts optional image embeddings and can insert them into the Llama token stream. This is one example of image information entering a text-encoder pathway; broader vision-encoder and model-specific integration details belong in [Multi-Encoder Integration](#9.3). [comfy/text_encoders/hunyuan_video.py:47-70]()

Sources: [comfy/text_encoders/hunyuan_video.py:47-70]()

## Natural-language concepts mapped to code entities

This map connects common terms in the encoding pipeline to symbols used by the implementation.

**Diagram: Prompt encoding concepts and shared code entities**

```mermaid
graph LR
    NaturalLanguage["Natural Language Space"]
    Prompt["Prompt"]
    Tokenization["Tokenization"]
    WeightedPrompt["Weighted prompting"]
    TextEncoding["Text encoding"]
    NaturalLanguage --> Prompt
    NaturalLanguage --> Tokenization
    NaturalLanguage --> WeightedPrompt
    NaturalLanguage --> TextEncoding
    Prompt --> SDTokenizer["SDTokenizer"]
    Tokenization --> TokenizeWithWeights["tokenize_with_weights"]
    WeightedPrompt --> ClipTokenWeightEncoder["ClipTokenWeightEncoder"]
    TextEncoding --> SDClipModel["SDClipModel"]
```

Sources: [comfy/sd1_clip.py:27-45](), [comfy/sd1_clip.py:81-91]()

**Diagram: Model names and their multi-encoder code entities**

```mermaid
graph LR
    ModelFamilies["Model families"]
    SDXL["SDXL"]
    SD3["SD3"]
    HiDream["HiDream"]
    HunyuanVideo["Hunyuan Video"]
    ModelFamilies --> SDXL
    ModelFamilies --> SD3
    ModelFamilies --> HiDream
    ModelFamilies --> HunyuanVideo
    SDXL --> SDXLTokenizer["SDXLTokenizer"]
    SDXL --> SDXLClipModel["SDXLClipModel"]
    SD3 --> SD3Tokenizer["SD3Tokenizer"]
    SD3 --> SD3ClipModel["SD3ClipModel"]
    HiDream --> HiDreamTokenizer["HiDreamTokenizer"]
    HiDream --> HiDreamTEModel["HiDreamTEModel"]
    HunyuanVideo --> HunyuanVideoTokenizer["HunyuanVideoTokenizer"]
    HunyuanVideo --> HunyuanVideoClipModel["HunyuanVideoClipModel"]
```

Sources: [comfy/sdxl_clip.py:24-62](), [comfy/text_encoders/sd3_clip.py:41-84](), [comfy/text_encoders/hidream.py:10-65](), [comfy/text_encoders/hunyuan_video.py:47-107]()

## Child pages

- [Text Encoder Architectures](#9.1) — CLIP, T5, Llama, BERT and specialized encoder implementations.
- [Tokenization System](#9.2) — Tokenizer variants, custom embeddings, templates, and weighted prompting.
- [Multi-Encoder Integration](#9.3) — Combining text and vision encoders and model-specific multimodal conditioning.

Sources: [comfy/sd1_clip.py:27-45](), [comfy/sdxl_clip.py:24-62](), [comfy/text_encoders/sd3_clip.py:41-84](), [comfy/text_encoders/hunyuan_video.py:47-107]()

---

