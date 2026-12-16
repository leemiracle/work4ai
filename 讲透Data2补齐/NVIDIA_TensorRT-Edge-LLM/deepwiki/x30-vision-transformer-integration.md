<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-Edge-LLM · extra page Vision Transformer Integration · fetched 2026-11-22 -->

# Vision Transformer Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdParty/stb/stb_image_resize2.h](3rdParty/stb/stb_image_resize2.h)
- [cpp/builder/visualBuilder.cpp](cpp/builder/visualBuilder.cpp)

</details>



## Purpose and Scope

This page documents the Vision Transformer (ViT) integration system in TensorRT-Edge-LLM, which enables Vision-Language Model (VLM) support. The ViT component processes image inputs and generates embeddings that are subsequently fused with text embeddings in the LLM backbone. This page covers the `VisualBuilder` class, optimization profile configurations for different ViT architectures (including Qwen, InternVL, Phi-4-MM, Nemotron-Omni, Gemma4, and Cosmos3), FP8 quantization workflows, embedding fusion mechanisms, and the family of `ViTRunner` execution classes.

For information about multimodal model support and embedding fusion strategies, see [Multimodal Support](7.2). For details on the LLM backbone integration, see [Supported Multimodal Models](7.2.1).

Sources: [cpp/builder/visualBuilder.cpp:1-43]()

---

## Overview and Data Flow

Vision Transformer integration follows a two-stage deployment model: first, the ViT component is built into a separate TensorRT engine using `VisualBuilder`, then at inference time, specialized `ViTRunner` subclasses process preprocessed images to produce token embeddings that are fed into the LLM engine.

```mermaid
graph TB
    subgraph "Natural Language Space"
        IMG["Raw Image Input"]
        PREPROC["Image Preprocessing & Resizing"]
        VIT_ENGINE["Visual TensorRT Engine<br/>visual.engine"]
        EMBEDS["Image Embeddings"]
    end
    
    subgraph "Code Entity Space (C++)"
        BUILDER["builder::VisualBuilder<br/>(cpp/builder/visualBuilder.cpp)"]
        RUNNER_BASE["multimodal::ViTRunner<br/>(cpp/multimodal/viTRunner.h)"]
        QWEN_RUNNER["multimodal::QwenViTRunner<br/>(cpp/multimodal/qwenViTRunner.h)"]
        INTERN_RUNNER["multimodal::InternViTRunner<br/>(cpp/multimodal/internViTRunner.h)"]
        GEMMA_RUNNER["multimodal::Gemma4ViTRunner<br/>(cpp/multimodal/gemma4ViTRunner.h)"]
        COSMOS_RUNNER["multimodal::Cosmos3EdgeViTRunner<br/>(cpp/multimodal/cosmos3EdgeViTRunner.h)"]
    end
    
    IMG --> PREPROC
    PREPROC --> RUNNER_BASE
    BUILDER -- "Serializes" --> VIT_ENGINE
    VIT_ENGINE -.-> RUNNER_BASE
    RUNNER_BASE --> EMBEDS
    
    RUNNER_BASE -.-> QWEN_RUNNER
    RUNNER_BASE -.-> INTERN_RUNNER
    RUNNER_BASE -.-> GEMMA_RUNNER
    RUNNER_BASE -.-> COSMOS_RUNNER
```

Sources: [cpp/builder/visualBuilder.cpp:44-148]()

---

## VisualBuilder Class and Architecture

The `VisualBuilder` class handles the parsing of vision-specific ONNX models, compilation flags, weight file dependencies, and TensorRT optimization profiles.

```mermaid
graph TB
    subgraph "Natural Language Space"
        CFG_PARSER["Configuration Parser"]
        NET_BUILDER["TensorRT Network Constructor"]
        PROFILE_SETUP["Optimization Profile Setup"]
    end
    
    subgraph "Code Entity Space (C++)"
        VISUAL_BUILDER["builder::VisualBuilder<br/>(cpp/builder/visualBuilder.h)"]
        BUILD_METHOD["builder::VisualBuilder::build<br/>(cpp/builder/visualBuilder.cpp)"]
        PARSE_METHOD["builder::VisualBuilder::parseConfig<br/>(cpp/builder/visualBuilder.cpp)"]
        WEIGHT_COPY["file_io::copyFile<br/>(cpp/common/fileUtils.h)"]
    end
    
    VISUAL_BUILDER --> BUILD_METHOD
    BUILD_METHOD --> PARSE_METHOD
    PARSE_METHOD --> CFG_PARSER
    BUILD_METHOD --> NET_BUILDER
    BUILD_METHOD --> PROFILE_SETUP
    BUILD_METHOD --> WEIGHT_COPY
```

Sources: [cpp/builder/visualBuilder.h:36-167](), [cpp/builder/visualBuilder.cpp:44-148]()

---

## ViTRunner Implementation Family

The `ViTRunner` hierarchy manages the execution lifecycle of vision models at runtime, binding tensor memory and handling modality-specific pre-processing and embedding extractions.

### Base and Specialized Runners
- `ViTRunner`: Base execution interface for vision transformer inference [cpp/builder/visualBuilder.h:36-43]().
- `QwenViTRunner`: Handles dynamic spatial resolution and rotary position embeddings for Qwen-VL.
- `InternViTRunner`: Manages tiled block processing for InternVL models.
- `Gemma4ViTRunner`: Executes unified multimodal budgeting for Gemma4.
- `Cosmos3EdgeViTRunner`: Manages specialized encoders for multimodal reasoning pipelines.

Sources: [cpp/builder/visualBuilder.cpp:150-205]()

---

## Optimization Profile Configuration

The `VisualBuilder` configures dynamic shape profiles depending on the target architecture to accommodate variable image token counts and tile sizes.

| Model Family | Primary Dynamic Dimension | Profile Management Function |
|--------------|---------------------------|-----------------------------|
| Qwen ViT | `HW` (flattened tokens) | `setupQwenViTProfile` |
| InternVL / Phi-4-MM | `num_blocks` | `setupInternPhi4ViTProfile` |
| Nemotron-Omni | `num_tiles` | `setupNemotronOmniViTProfile` |
| Gemma4 | `num_images` / `num_tokens` | `setupGemma4ViTProfile` |
| Cosmos3 | `num_tokens` | `setupCosmos3ViTProfile` |

For InternVL and Phi-4-MM models, block counts are derived from token limits:
- `minBlocks = minImageTokens / 256` [cpp/builder/visualBuilder.cpp:337]()
- `maxBlocks = maxImageTokens / 256` [cpp/builder/visualBuilder.cpp:339]()

Sources: [cpp/builder/visualBuilder.cpp:217-252](), [cpp/builder/visualBuilder.cpp:327-356]()

---

## FP8 Quantization and Embedding Fusion

### FP8 Quantization for Vision Models
Vision Transformers support FP8 quantization to reduce memory overhead and accelerate tensor throughput. When quantization configurations are exported via the Python pipeline, the underlying TensorRT engine parses FP8 weights and activations. When `profilingDetailed` is enabled in `VisualBuilderConfig`, the builder assigns `nvinfer1::ProfilingVerbosity::kDETAILED` to analyze layer-wise latencies of quantized primitives [cpp/builder/visualBuilder.cpp:89-93]().

### Embedding Fusion
Once the `visual.engine` executes on an image input, the resulting feature embeddings `[N, hidden_size]` are passed to the multimodal processing stage. These embeddings replace placeholder sentinel tokens in the text sequence, achieving seamless embedding fusion before entering the core LLM execution engine.

Sources: [cpp/builder/visualBuilder.cpp:89-93]()

---

## Build Process Flow and Configuration Files

The `VisualBuilder::build()` pipeline executes the following sequence:
1. **Plugin Loading**: Invokes `loadEdgellmPluginLib()` to register vision-specific custom operations [cpp/builder/visualBuilder.cpp:47]().
2. **Configuration Parsing**: Reads `config.json` to determine model type (`mModelType`) and resolution properties [cpp/builder/visualBuilder.cpp:50-53]().
3. **Compilation Workarounds**: Applies specialized compilation flags (`lunowudFlags`) to fuse projections safely [cpp/builder/visualBuilder.cpp:58-62]().
4. **Network Creation & Parsing**: Constructs the TensorRT builder and parses `model.onnx` [cpp/builder/visualBuilder.cpp:65-77]().
5. **Optimization Profile Setup**: Configures dynamic dimensions [cpp/builder/visualBuilder.cpp:96-99]().
6. **Weight File Staging**: Copies model-specific weight files (such as `phi4mm_gn_proj.safetensors` or `nemotron_omni_embedder.safetensors`) into the target engine directory [cpp/builder/visualBuilder.cpp:114-132]().
7. **Serialization**: Serializes and saves `visual.engine` alongside metadata [cpp/builder/visualBuilder.cpp:135-146]().

Sources: [cpp/builder/visualBuilder.cpp:44-148]()

---

