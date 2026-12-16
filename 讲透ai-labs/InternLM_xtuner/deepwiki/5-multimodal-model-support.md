<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/xtuner · page 5 Multimodal Model Support · fetched 2026-11-19 -->

# Multimodal Model Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xtuner/v1/engine/config.py](xtuner/v1/engine/config.py)
- [xtuner/v1/model/compose/intern_s1/intern_s1_config.py](xtuner/v1/model/compose/intern_s1/intern_s1_config.py)
- [xtuner/v1/model/compose/internvl/__init__.py](xtuner/v1/model/compose/internvl/__init__.py)
- [xtuner/v1/model/compose/internvl/internvl_config.py](xtuner/v1/model/compose/internvl/internvl_config.py)
- [xtuner/v1/model/compose/internvl/modeling_internvl.py](xtuner/v1/model/compose/internvl/modeling_internvl.py)
- [xtuner/v1/model/compose/internvl/modeling_projector.py](xtuner/v1/model/compose/internvl/modeling_projector.py)
- [xtuner/v1/model/compose/internvl/modeling_vision.py](xtuner/v1/model/compose/internvl/modeling_vision.py)
- [xtuner/v1/model/compose/qwen3_vl/qwen3_vl_config.py](xtuner/v1/model/compose/qwen3_vl/qwen3_vl_config.py)
- [xtuner/v1/ops/others.py](xtuner/v1/ops/others.py)

</details>



XTuner V1 provides robust, high-performance support for Multimodal Large Language Models (MLLMs). It accommodates advanced architectures such as **InternS1**, **Qwen3-VL**, **Qwen3.5-VL**, **InternVL**, and **GLM-5.3-VL**. These models seamlessly integrate high-resolution vision encoders with powerful dense or Mixture-of-Experts (MoE) language backbones via specialized projection layers and unified training pipelines.

For deep technical details on model construction, see [Vision-Language Model Architecture](#5.1). For specifics on data preparation, tokenization, and execution, see [Multimodal Training and Inference](#5.2).

## Multimodal Architecture Overview

The multimodal support in XTuner isolates vision and language components while binding them through the `BaseComposeConfig` and model building abstractions [xtuner/v1/engine/config.py:11-15](). A typical model consists of a **Vision Tower** (e.g., `InternS1VisionConfig`, `Qwen3VLVisionConfig`, `InternVLVisionConfig`), a **Multimodal Projector**, and a **Language Model**.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        IMG["ImageVideoInput"]
        TXT["TextPromptInput"]
    end

    subgraph "CodeEntitySpace"
        VE["InternS1VisionModel / Qwen3VLVisionModel<br/>xtuner/v1/model/compose/"]
        PROJ["InternS1MultiModalProjector / Qwen3VLProjector<br/>xtuner/v1/model/compose/"]
        LLM["Qwen3MoE / Qwen3VLForConditionalGeneration<br/>xtuner/v1/model/compose/"]
    end

    IMG --> VE
    VE -->|VisualFeatures| PROJ
    PROJ -->|VisualEmbeddings| LLM
    TXT -->|Tokenization| LLM
    LLM -->|NextTokenPrediction| OUT["ResponseOutput"]

    style VE stroke-dasharray: 5 5
    style LLM stroke-dasharray: 5 5
```

Sources: [xtuner/v1/model/compose/intern_s1/intern_s1_config.py:23-87](), [xtuner/v1/model/compose/qwen3_vl/qwen3_vl_config.py:25-82](), [xtuner/v1/model/compose/internvl/internvl_config.py:21-83]()

### Supported Model Families
*   **InternS1**: Configured via `InternS1BaseConfig` [xtuner/v1/model/compose/intern_s1/intern_s1_config.py:89-114]() with pixel-shuffle downsampling and dynamic patching.
*   **Qwen3-VL**: Configured via `Qwen3VLBaseConfig` [xtuner/v1/model/compose/qwen3_vl/qwen3_vl_config.py:84-121](), featuring DeepStack visual indices and 3D rotary positional embeddings (MRoPE).
*   **Qwen3.5-VL**: Extends Qwen3 with advanced DeepStack visual indexing and split-expert MoE integration.
*   **InternVL**: Implemented through `InternVLBaseConfig` [xtuner/v1/model/compose/internvl/internvl_config.py:85-120]() and `InternVLForConditionalGeneration` [xtuner/v1/model/compose/internvl/modeling_internvl.py:16-29](), bridging vision towers with HuggingFace key-mapping compatibility.
*   **GLM-5.3-VL**: Incorporates specialized vision components alongside sparse multi-latent attention language backbones.

For details, see [Vision-Language Model Architecture](#5.1).

## Multimodal Data Protocol and Flow

XTuner coordinates multimodal training inputs using unified sequence representations. Image tensors, grid dimensions, and mask flags flow through specialized tokenizers and collation functions before reaching model forward methods.

```mermaid
graph LR
    subgraph "DataProcessing"
        DS["DatasetLoad"] --> TOK["MLLMTokenizeFunction"]
    end

    subgraph "SequenceConstruction"
        TOK --> COL["MultimodalCollator"]
        COL --> SC["SequenceContext"]
    end

    subgraph "ExecutionSpace"
        SC --> FWD["Qwen3VLForConditionalGeneration.forward"]
        FWD --> VIS["ExtractVisualFeatures"]
        FWD --> EMB["EmbedTokensAndMerge"]
    end

    style SC stroke-dasharray: 5 5
```

Sources: [xtuner/v1/model/compose/qwen3_vl/qwen3_vl_config.py:84-106](), [xtuner/v1/model/compose/internvl/modeling_internvl.py:16-29]()

For details, see [Multimodal Training and Inference](#5.2).

## Training and Inference Pipeline

The multimodal training pipeline integrates image/video preprocessing, frozen or trainable vision encoder hooks, projector mapping, and hybrid packing for pretraining or fine-tuning workflows.

1.  **Configuration & Initialization**: Model parameters and freeze flags (`freeze_vision`, `freeze_projector`, `freeze_language`) are configured using Pydantic schemas [xtuner/v1/model/compose/intern_s1/intern_s1_config.py:105-107]().
2.  **Preprocessing & Tokenization**: Inputs are parsed into pixel values, grid dimensions, and text token ids via custom dataset handlers.
3.  **Forward Pass & Feature Fusion**: Visual tokens are extracted, projected, and interleaved into the language embedding stream according to positional masks.
4.  **Inference**: Supports streaming generation, multimodal chat prompts, and adapter loading via the command-line interface.

For details on data pipelines, hybrid packing, and chat inference, see [Multimodal Training and Inference](#5.2).

## Child Pages
- [Vision-Language Model Architecture](#5.1): Detailed breakdown of `InternS1`, `Qwen3-VL`, `Qwen3.5-VL`, `InternVL`, and `GLM-5.3-VL` vision towers, projectors, feature merging, and MRoPE.
- [Multimodal Training and Inference](#5.2): Guide to image/video preprocessing, MLLM tokenization, `prepare_inputs_labels_for_multimodal`, hybrid packing, and chat inference.

Sources: [xtuner/v1/model/compose/intern_s1/intern_s1_config.py:23-114](), [xtuner/v1/model/compose/qwen3_vl/qwen3_vl_config.py:25-121](), [xtuner/v1/model/compose/internvl/internvl_config.py:21-120]()

---

