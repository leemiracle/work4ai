<!-- source: DeepWiki mcp.deepwiki.com · repo FlashML-org/FreeToken · page 7 Multimodal (Vision) Support · fetched 2026-11-19 -->

# Multimodal (Vision) Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [python/freetoken/mm/__init__.py](python/freetoken/mm/__init__.py)
- [python/freetoken/mm/config.py](python/freetoken/mm/config.py)
- [tests/README.md](tests/README.md)
- [tests/mm/test_processor.py](tests/mm/test_processor.py)
- [tests/tokenizer/test_mm_tokenize.py](tests/tokenizer/test_mm_tokenize.py)

</details>



FreeToken provides comprehensive support for multimodal models, specifically focusing on vision capabilities. This page offers a high-level overview of how FreeToken handles image ingestion, processes visual data, integrates vision towers, manages an encoder cache, and schedules encoder jobs. For detailed information on each component, please refer to the linked child pages.

## Multimodal Processors and Placeholder Expansion

FreeToken employs a flexible `MMProcessor` architecture to handle the model-specific nuances of multimodal input. Each supported multimodal model family (e.g., Qwen-VL, GLM-5.3, Gemma4, Muse-Glimmer, MiniMax-M3) has its own `MMProcessor` implementation, responsible for converting raw image data into a format suitable for the language model. This involves tasks such as computing `grid_thw` (grid dimensions for image patches), clamping image token budgets, generating M-RoPE positions, and loading media. The `get_mm_processor` factory function [python/freetoken/mm/processor.py:215]() is used to instantiate the correct processor for a given model.

During tokenization, image placeholders in the input prompt are expanded into a sequence of special tokens. These tokens include a unique `pad_value` derived from the image's hash, which helps the system identify and manage image-related tokens [python/freetoken/mm/__init__.py:17-18](). The `MM_PAD_SHIFT_VALUE` [python/freetoken/mm/__init__.py:9]() ensures these pseudo-IDs do not conflict with regular vocabulary tokens.

For details, see [Multimodal Processors and Placeholder Expansion](#7.1).

## Vision Towers and Encoder Cache

Vision towers are the neural network components responsible for extracting features from images. FreeToken integrates various vision encoder implementations, which can differ in their use of patch embeddings, 2D/3D RoPE (Rotary Position Embeddings), and pixel-shuffle/merger techniques.

To optimize performance and avoid redundant computations, FreeToken utilizes an encoder cache. This cache stores the encoded features of images that have been processed previously, allowing for quick retrieval if the same image is encountered again [tests/tokenizer/test_mm_tokenize.py:76-80](). The system also supports engine-side encoder warmup and execution, ensuring that vision encoders are ready and efficient when needed.

For details, see [Vision Towers and Encoder Cache](#7.2).

## Multimodal Pipeline Overview

The following diagram illustrates the high-level flow of multimodal data within FreeToken, from image ingestion to its integration into the language model's input.

```mermaid
graph TD
    subgraph "User Input"
        A[Raw Image Data] --> B{Prompt with Image Placeholder};
    end

    subgraph "Tokenization & Preprocessing"
        B --> C[TokenizeManager.tokenize()];
        C --> D{MMProcessor.process()};
        D -- "MMItem (hash, grid_thw, num_tokens)" --> E[MMProcessor.prompt_replacement()];
        E -- "Expanded Input IDs" --> F[TokenizeMsg.input_ids];
        F -- "MMItem.offsets, mrope_positions" --> G[TokenizeMsg.mm_items, TokenizeMsg.mrope_positions];
    end

    subgraph "Encoder Execution & Cache"
        G --> H{Encoder Cache};
        H -- "Cache Hit" --> I[Cached Image Features];
        H -- "Cache Miss" --> J[Vision Tower (e.g., QwenVLVisionModel)];
        J -- "Encoded Features" --> K[Engine-side Encoder Warmup/Execution];
        K --> I;
    end

    subgraph "Language Model Input"
        I --> L[Embeddings Layer];
        L --> M[LLM Inference];
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#bfb,stroke:#333,stroke-width:2px
    style I fill:#bfb,stroke:#333,stroke-width:2px
    style J fill:#bfb,stroke:#333,stroke-width:2px
    style K fill:#bfb,stroke:#333,stroke-width:2px
    style L fill:#ffb,stroke:#333,stroke-width:2px
    style M fill:#ffb,stroke:#333,stroke-width:2px
```
Sources: [tests/tokenizer/test_mm_tokenize.py:61-74](), [tests/mm/test_processor.py:64-71](), [python/freetoken/mm/__init__.py:9-18]()

## Multimodal Configuration

FreeToken's multimodal behavior is controlled by `MultimodalConfig` [python/freetoken/mm/config.py:14-28](). This configuration allows users to disable specific encoders, specify the device for the embedding cache (`embed_cache_device`), control where encoder weights reside (`encoder_weights`), and set token budgets for images (`image_min_tokens`, `image_max_tokens`) [python/freetoken/mm/config.py:21-24](). Additional processor-specific arguments can be passed via `processor_kwargs` [python/freetoken/mm/config.py:26]().

```mermaid
graph TD
    subgraph "MultimodalConfig"
        A[disabled_encoders: frozenset[str]] --> B(e.g., "vision", "audio");
        C[embed_cache_device: "cpu" | "cuda"] --> D(Location for encoded items);
        E[encoder_weights: "gpu" | "host"] --> F(Location for encoder block weights);
        G[image_min_tokens: int | None] --> H(Minimum image token budget);
        I[image_max_tokens: int | None] --> J(Maximum image token budget);
        K[processor_kwargs: dict[str, Any]] --> L(Extra args for image processor);
    end

    subgraph "Derived Properties"
        M[text_model_only: bool] --> N(True if all encoders are disabled);
    end

    A --- M;
    B --- M;
    C --- M;
    D --- M;
    E --- M;
    F --- M;
    G --- M;
    H --- M;
    I --- M;
    J --- M;
    K --- M;
    L --- M;

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#bbf,stroke:#333,stroke-width:2px
    style N fill:#bbf,stroke:#333,stroke-width:2px
```
Sources: [python/freetoken/mm/config.py:14-32]()

## Testing Multimodal Support

FreeToken's multimodal capabilities are rigorously tested using real model checkpoints. Tests for image tokenization and processor functionality are located in `tests/tokenizer/test_mm_tokenize.py` [tests/tokenizer/test_mm_tokenize.py:1](). These tests are marked with `pytest.mark.needs_weights` and require specific environment variables to be set, pointing to local checkpoints for models like Qwen-VL, Gemma-4, GLM-5.3, Muse-Glimmer, and MiniMax-M3 [tests/tokenizer/test_mm_tokenize.py:13-22](). This ensures that the multimodal pipeline functions correctly with actual model configurations and weights.

Sources: [tests/tokenizer/test_mm_tokenize.py:1-30](), [tests/README.md:51-57]()

---

