<!-- source: DeepWiki mcp.deepwiki.com · repo kellyvv/PhoneClaw · extra page Gemma 4 Model Architecture (MLX) · fetched 2026-11-16 -->

# Gemma 4 Model Architecture (MLX)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLM/MLX/Gemma4/Gemma4AudioFeatureExtractor.swift](LLM/MLX/Gemma4/Gemma4AudioFeatureExtractor.swift)
- [LLM/MLX/Gemma4/Gemma4AudioModel.swift](LLM/MLX/Gemma4/Gemma4AudioModel.swift)
- [LLM/MLX/Gemma4/Gemma4Config.swift](LLM/MLX/Gemma4/Gemma4Config.swift)
- [LLM/MLX/Gemma4/Gemma4LanguageModel.swift](LLM/MLX/Gemma4/Gemma4LanguageModel.swift)
- [LLM/MLX/Gemma4/Gemma4Model.swift](LLM/MLX/Gemma4/Gemma4Model.swift)
- [LLM/MLX/Gemma4/Gemma4Processor.swift](LLM/MLX/Gemma4/Gemma4Processor.swift)
- [LLM/MLX/Gemma4/Gemma4Registration.swift](LLM/MLX/Gemma4/Gemma4Registration.swift)
- [LLM/MLX/Gemma4/Gemma4RoPE.swift](LLM/MLX/Gemma4/Gemma4RoPE.swift)
- [LLM/MLX/Gemma4/Gemma4TextModel.swift](LLM/MLX/Gemma4/Gemma4TextModel.swift)
- [LLM/MLX/Gemma4/Gemma4VisionModel.swift](LLM/MLX/Gemma4/Gemma4VisionModel.swift)

</details>



This page provides the technical implementation details of the Gemma 4 multimodal model within the MLX Swift framework. The architecture supports text, vision (SigLIP-based), and audio modalities, utilizing Metal-accelerated operations for efficient on-device inference on macOS and development environments.

## Top-Level Model Orchestration

The `Gemma4Model` class serves as the central hub, orchestrating the data flow between the language model transformer and the multimodal encoders. It implements the `VLMModel` and `KVCacheDimensionProvider` protocols to integrate with the broader PhoneClaw inference pipeline [LLM/MLX/Gemma4/Gemma4Model.swift:9-10]().

### Data Flow and Embedding Injection
The model handles multimodal inputs by converting raw data into a unified embedding space before passing them to the language model.

1.  **Text Processing**: Input IDs are converted to embeddings via `languageModel.model.embedTokens` and scaled by `embedScale` [LLM/MLX/Gemma4/Gemma4Model.swift:76-77]().
2.  **Vision Injection**: If `pixelValues` are present, the `visionTower` encodes the image. These features are projected to the text hidden dimension using `embedVision` and then scattered into the `inputsEmbeds` array at positions marked by the `<|image|>` token ID [LLM/MLX/Gemma4/Gemma4Model.swift:90-113]().
3.  **Audio Injection**: Similarly, audio features are processed by the `audioTower`, projected via `embedAudio`, and scattered into the embedding sequence at positions marked by the `<|audio|>` token ID [LLM/MLX/Gemma4/Gemma4Model.swift:116-148]().
4.  **Per-Layer Input (PLE)**: For 2B/4B models, the architecture utilizes Per-Layer Embeddings. Token IDs (excluding multimodal markers) are used to look up layer-specific offsets that are added to the hidden states at each decoder layer [LLM/MLX/Gemma4/Gemma4Model.swift:80-88]().

### Architecture Overview
The following diagram illustrates the relationship between the top-level model and its constituent towers.

**Gemma 4 Multimodal Composition**
```mermaid
graph TD
    subgraph "Gemma4Model [LLM/MLX/Gemma4/Gemma4Model.swift]"
        A["languageModel (Gemma4LanguageModel)"]
        B["visionTower (Gemma4VisionModel)"]
        C["audioTower (Gemma4AudioEncoder)"]
        D["embedVision (Gemma4MultimodalProjector)"]
        E["embedAudio (Gemma4MultimodalProjector)"]
    end

    Input_IDs --> A
    Images --> B --> D --> A
    Audio_Features --> C --> E --> A
    A --> Logits
```
Sources: [LLM/MLX/Gemma4/Gemma4Model.swift:11-15](), [LLM/MLX/Gemma4/Gemma4Model.swift:68-74]()

---

## Language Model Transformer

The core of Gemma 4 is a decoder-only transformer represented by `Gemma4LanguageModel` [LLM/MLX/Gemma4/Gemma4LanguageModel.swift:95](). It features several specialized components to optimize performance and memory.

### Decoder Layers and PLE
Each `Gemma4DecoderLayer` contains a self-attention block and an MLP block [LLM/MLX/Gemma4/Gemma4LanguageModel.swift:62-73](). A distinctive feature of Gemma 4 is the **PLE (Per-Layer Embedding) gating** mechanism:
- Hidden states are passed through a `perLayerInputGate` and a GELU activation [LLM/MLX/Gemma4/Gemma4LanguageModel.swift:78-79]().
- The result is multiplied by the per-layer input (`pli`) and projected back to the hidden dimension before being added to the residual stream [LLM/MLX/Gemma4/Gemma4LanguageModel.swift:80-84]().

### KV Cache Sharing
To reduce memory pressure, Gemma 4 supports KV cache sharing across layers. The `layerIdxToCacheIdx` mapping determines which physical cache index a specific layer should use [LLM/MLX/Gemma4/Gemma4LanguageModel.swift:126-139](). Layers beyond the `firstKvSharedLayerIdx` reuse the cache of earlier layers based on whether they are "full_attention" or "sliding_attention" [LLM/MLX/Gemma4/Gemma4LanguageModel.swift:131-137]().

### Attention Mechanism
The `Gemma4Attention` module handles both standard and sliding window attention [LLM/MLX/Gemma4/Gemma4TextModel.swift:76](). It supports:
- **Query/Key Normalization**: `q_norm` and `k_norm` are applied before RoPE [LLM/MLX/Gemma4/Gemma4TextModel.swift:144-193]().
- **Quantized SDPA**: If a `QuantizedKVCache` is used, it utilizes `quantizedScaledDotProductAttention` for efficient inference [LLM/MLX/Gemma4/Gemma4TextModel.swift:154-169]().

Sources: [LLM/MLX/Gemma4/Gemma4LanguageModel.swift:9-91](), [LLM/MLX/Gemma4/Gemma4TextModel.swift:76-193]()

---

## Vision Tower (SigLIP)

The `Gemma4VisionModel` is a Vision Transformer (ViT) based on the SigLIP architecture [LLM/MLX/Gemma4/Gemma4VisionModel.swift:234]().

| Component | Description |
| :--- | :--- |
| `Gemma4VisionPatchEmbedder` | Converts image pixels into patches of size `patchSize` (default 16) and adds 2D position embeddings [LLM/MLX/Gemma4/Gemma4VisionModel.swift:162-211](). |
| `Gemma4ClippableLinear` | A linear layer with optional input/output clipping to maintain numerical stability [LLM/MLX/Gemma4/Gemma4VisionModel.swift:95-129](). |
| `Gemma4VisionAttention` | Implements multidimensional RoPE (Rotary Positional Embeddings) for spatial awareness [LLM/MLX/Gemma4/Gemma4VisionModel.swift:214-231](). |

The `Gemma4VisionModel` processes the image through multiple `Gemma4VisionEncoderLayer` blocks and finally pools the output to a fixed token length (default 280) using a `Gemma4VisionPoolingLayer` [LLM/MLX/Gemma4/Gemma4VisionModel.swift:257-269]().

Sources: [LLM/MLX/Gemma4/Gemma4VisionModel.swift:9-269]()

---

## Audio Pipeline

The audio pipeline consists of a feature extractor and a convolutional encoder.

### Feature Extraction
The `Gemma4AudioFeatureExtractor` converts raw PCM samples into Log-Mel Spectrograms [LLM/MLX/Gemma4/Gemma4AudioFeatureExtractor.swift:12]():
1.  **Resampling**: Linearly resamples input to the target rate (16kHz) [LLM/MLX/Gemma4/Gemma4AudioFeatureExtractor.swift:52-58]().
2.  **STFT**: Applies a Hann window and computes the Real FFT [LLM/MLX/Gemma4/Gemma4AudioFeatureExtractor.swift:71-74]().
3.  **Mel Filterbank**: Projects the spectrum onto Mel bins [LLM/MLX/Gemma4/Gemma4AudioFeatureExtractor.swift:75]().
4.  **Log-Scaling**: Applies a floor and computes the natural logarithm [LLM/MLX/Gemma4/Gemma4AudioFeatureExtractor.swift:76-81]().

### Audio Encoder
The `Gemma4AudioEncoder` (also referred to as the audio tower) uses a series of `Gemma4AudioConvBlock` layers to downsample the audio features [LLM/MLX/Gemma4/Gemma4AudioModel.swift:47-92](). It incorporates `Gemma4AudioRelativePositionEmbedding` to provide temporal context within the attention mechanism [LLM/MLX/Gemma4/Gemma4AudioModel.swift:133-160]().

Sources: [LLM/MLX/Gemma4/Gemma4AudioFeatureExtractor.swift:50-93](), [LLM/MLX/Gemma4/Gemma4AudioModel.swift:94-131]()

---

## Positional Encoding (RoPE)

Gemma 4 uses specialized Rotary Positional Embeddings (RoPE).

### Proportional RoPE
The `ProportionalRoPE` class implements a variant where frequencies are computed relative to the full head dimension, but rotation is only applied to a subset of dimensions defined by the `partialRotaryFactor` [LLM/MLX/Gemma4/Gemma4RoPE.swift:12-24](). It follows the "rotate_half" convention [LLM/MLX/Gemma4/Gemma4RoPE.swift:48-56]().

### Multidimensional RoPE
For the vision tower, `gemma4ApplyMultidimensionalRoPE` applies rotations based on 2D coordinates (x, y). It splits the head dimension into parts, each corresponding to a spatial dimension, and applies independent sinusoidal scaling [LLM/MLX/Gemma4/Gemma4VisionModel.swift:55-91]().

Sources: [LLM/MLX/Gemma4/Gemma4RoPE.swift:5-121](), [LLM/MLX/Gemma4/Gemma4VisionModel.swift:55-91]()

---

## Processor and Registration

The `Gemma4Processor` handles the preprocessing of user inputs (text, images, and audio) into the `LMInput` format required by the model [LLM/MLX/Gemma4/Gemma4Processor.swift:21]().

### Image Preprocessing
Images are resized while preserving aspect ratio using `aspectRatioPreservingResize` [LLM/MLX/Gemma4/Gemma4Processor.swift:131](). The target size is calculated based on a "pixel budget" derived from the `maxSoftTokens` (default 160 for mobile) and the patch size [LLM/MLX/Gemma4/Gemma4Processor.swift:134-142]().

### Model Registration
The `Gemma4Registration` enum provides a static `register()` function that must be called at app startup [LLM/MLX/Gemma4/Gemma4Registration.swift:40](). It registers:
-   **Model Type**: "gemma4" in both `LLMTypeRegistry` and `VLMTypeRegistry` [LLM/MLX/Gemma4/Gemma4Registration.swift:41-49]().
-   **Processor Type**: "Gemma4Processor" in `VLMProcessorTypeRegistry` [LLM/MLX/Gemma4/Gemma4Registration.swift:51-57]().

**Model Registration and Initialization**
```mermaid
graph LR
    subgraph "Initialization [LLM/MLX/Gemma4/Gemma4Registration.swift]"
        Reg["Gemma4Registration.register()"]
    end

    subgraph "Registry [MLXLLM / MLXVLM]"
        LLMReg["LLMTypeRegistry"]
        VLMReg["VLMTypeRegistry"]
        ProcReg["VLMProcessorTypeRegistry"]
    end

    Reg --> LLMReg
    Reg --> VLMReg
    Reg --> ProcReg

    subgraph "Runtime Entities"
        M["Gemma4Model [LLM/MLX/Gemma4/Gemma4Model.swift]"]
        P["Gemma4Processor [LLM/MLX/Gemma4/Gemma4Processor.swift]"]
    end

    LLMReg -.->|"creates"| M
    VLMReg -.->|"creates"| M
    ProcReg -.->|"creates"| P
```
Sources: [LLM/MLX/Gemma4/Gemma4Registration.swift:40-58](), [LLM/MLX/Gemma4/Gemma4Model.swift:9](), [LLM/MLX/Gemma4/Gemma4Processor.swift:21]()

---

