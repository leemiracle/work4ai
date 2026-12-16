<!-- source: DeepWiki mcp.deepwiki.com · repo chopratejas/headroom · page 14 Image Compression · fetched 2026-11-19 -->

# Image Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [.gitleaks.toml](.gitleaks.toml)
- [headroom/image/compressor.py](headroom/image/compressor.py)
- [headroom/image/onnx_router.py](headroom/image/onnx_router.py)
- [headroom/image/trained_router.py](headroom/image/trained_router.py)
- [headroom/memory/models.py](headroom/memory/models.py)
- [headroom/models/ml_models.py](headroom/models/ml_models.py)
- [headroom/onnx_runtime.py](headroom/onnx_runtime.py)
- [headroom/paths.py](headroom/paths.py)
- [headroom/proxy/handlers/_debug_dump.py](headroom/proxy/handlers/_debug_dump.py)
- [headroom/relevance/embedding.py](headroom/relevance/embedding.py)
- [tests/test_image_compression.py](tests/test_image_compression.py)
- [tests/test_image_compressor.py](tests/test_image_compressor.py)
- [tests/test_image_ocr_api_compat.py](tests/test_image_ocr_api_compat.py)
- [tests/test_paths.py](tests/test_paths.py)

</details>



Headroom provides a dedicated image token optimization pipeline aimed at significantly reducing the token cost of vision-based LLM requests. By detecting images embedded in chat messages, extracting the user’s query intent, and routing to an optimal compression technique using a trained ML model, Headroom achieves up to 99% token savings while maintaining semantic fidelity.

## Core Image Compression Pipeline Overview

The centerpiece of image compression in Headroom is the `ImageCompressor` class [headroom/image/compressor.py:116-164](). It performs a seamless multi-step process:

1.  **Image Detection**: Scans provider-specific message formats (OpenAI, Anthropic, Google) to identify images embedded as base64, `inlineData`, or URLs [headroom/image/compressor.py:174-190]().
2.  **Query Extraction**: Extracts the most relevant user prompt or question from message history that dictates how the image should be compressed [headroom/image/compressor.py:192-212]().
3.  **Technique Routing**: Uses the `TrainedRouter` (a fine-tuned MiniLM classifier combined with SigLIP image analysis) to determine the best compression approach for each image [headroom/image/trained_router.py:89-130]().
4.  **Transformation & Compression**: Applies the selected technique such as resizing, quality reduction, cropping, or OCR text extraction. The images are then re-encoded in formats compatible with the target LLM provider.
5.  **Savings Tracking**: Measures token savings from compression for telemetry and adaptation via the `CompressionResult` dataclass [headroom/image/compressor.py:101-114]().

Title: Image Optimization Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Text Query / Prompt"]
    end

    subgraph "Image Data Space"
        RawImage["Raw Image Data (base64, bytes, URL)"]
    end

    subgraph "Code Entity Space"
        [ImageCompressor] --> [TrainedRouter]
        [ImageCompressor] --> [TileOptimizer]
        [TrainedRouter] --> [MLModelRegistry]
        [ImageCompressor] --> [RapidOCR]
    end

    UserQuery --> [ImageCompressor]
    RawImage --> [ImageCompressor]
    [ImageCompressor] -- "classify(query, image)" --> [TrainedRouter]
    [TrainedRouter] -- "RouteDecision" --> [ImageCompressor]
    [ImageCompressor] -- "OCR Replacement" --> [RapidOCR]
    [ImageCompressor] -- "Tile snaps" --> [TileOptimizer]
    [TileOptimizer] --> OptimizedTokens["Optimized Image Tokens for Provider"]
```

**Sources:** [headroom/image/compressor.py:116-164](), [headroom/image/trained_router.py:89-130](), [headroom/image/tile_optimizer.py:15-21]()

---

## Image Compression Techniques

Headroom supports multiple specialized `Technique` strategies, each suited for particular query intents and image characteristics:

| Technique | Description | Approx. Token Savings | Implementation Overview |
| :--- | :--- | :--- | :--- |
| `TRANSCODE` | Replace image tokens entirely with OCR-extracted text description | ~99% | OCR-based text extraction and replacement [headroom/image/trained_router.py:61]() |
| `CROP` | Extract and keep only relevant image region | 50-90% | Region cropping based on query and image analysis [headroom/image/trained_router.py:62]() |
| `PRESERVE` | Keep full original image without compression | 0% | No token savings; used for fine-detail queries [headroom/image/trained_router.py:63]() |
| `FULL_LOW` | Use full image but reduce detail and quality | ~87% | Resize and lower quality [headroom/image/trained_router.py:64]() |

These techniques are represented as the `Technique` Enum in the router modules [headroom/image/trained_router.py:58-65]().

---

## Intelligent ML-Based Technique Routing

Determining the correct technique per image is driven by the `TrainedRouter`, which combines both textual and image signals for optimal decision-making.

### Signals used:

*   **Query Intent Classification**: A MiniLM transformer model fine-tuned on 1157 labeled examples predicts the compression intent based on the user's query text with 93.7% accuracy [headroom/image/trained_router.py:3-9, 89-130]().
*   **Image Property Analysis (SigLIP)**: A complementary SigLIP model extracts semantic image features like `has_text`, `is_document`, `is_complex`, and `has_small_details` to inform technique suitability [headroom/image/trained_router.py:68-75, 112-129]().

### ONNX Runtime Integration
To minimize dependencies and improve performance, Headroom provides `OnnxTechniqueRouter` [headroom/image/onnx_router.py:34-43](). This implementation uses INT8-quantized ONNX models for both the MiniLM classifier and SigLIP encoder, achieving a 15x size reduction compared to PyTorch versions [headroom/image/onnx_router.py:3-9](). Supply-chain integrity is maintained by pinning these artifacts to immutable commit SHAs [headroom/onnx_runtime.py:10-22]().

Title: Multimodal Routing Logic
```mermaid
graph TD
    subgraph "Input Processing"
        Query["query: str"]
        ImgData["image_data: bytes"]
    end

    subgraph "Model Components"
        [OnnxTechniqueRouter] -- "classify_query()" --> [MiniLM_ONNX]
        [OnnxTechniqueRouter] -- "analyze_image()" --> [SigLIP_ONNX]
    end

    subgraph "Output"
        [OnnxTechniqueRouter] -- "RouteDecision" --> Technique["Technique (Enum)"]
    end

    Query --> [OnnxTechniqueRouter]
    ImgData --> [OnnxTechniqueRouter]
```

**Sources:** [headroom/image/trained_router.py:89-130](), [headroom/image/onnx_router.py:34-181](), [headroom/onnx_runtime.py:1-22]()

---

## Provider-Specific Encoding and Token Estimation

After compression, images are encoded to formats optimized for each LLM provider. Token estimation is handled by pure-math optimizers to avoid unnecessary API calls:

*   **OpenAI**: Uses tile-based token estimation (e.g., 512x512 tiles). `find_optimal_openai_dimensions` snaps images to tile boundaries to maximize quality within a token tier [headroom/image/tile_optimizer.py:19, 82-100]().
*   **Anthropic**: Calculates tokens using `(width * height) / 750` after internal resizing to a 1.15 megapixel cap [headroom/image/tile_optimizer.py:16, 57-72]().

The token estimation logic is validated through extensive regression testing [tests/test_image_compression.py:40-110]().

---

## Integration with Headroom Proxy and SDK

Image compression is integrated through the following mechanisms:

*   **TransformPipeline**: Orchestrates the call to `ImageCompressor.compress()` as part of the broader request transformation sequence.
*   **Proxy Integration**: The proxy evaluates whether an image should be compressed based on budget, model limits, and relevance scoring.
*   **Relevance Scoring**: Semantic relevance for images can be scored using the `EmbeddingScorer`, which uses `fastembed` and `bge-small-en-v1.5` to match image content (or extracted text) against the user context [headroom/relevance/embedding.py:106-123]().

These integration details and decision rules are further explained in child pages:

*   [Image Compressor & ONNX Router](#14.1) — Detailed inner workings of `ImageCompressor`, ML technique selection using ONNX runtime, OCR backend abstraction (v1 vs v3 rapidocr), and provider-specific base64 encoding.
*   [Image Compression Decision & Proxy Integration](#14.2) — How the proxy decides to compress or skip images, relevance scoring from image memory ranker, and integration into proxy request lifecycles.

---

## Resource and Model Management

*   **Lazy Loading**: Models (MiniLM classifier, SigLIP image processor) are lazily loaded via the centralized `MLModelRegistry` to avoid redundant memory consumption and initialization overhead [headroom/models/ml_models.py:43-120](), [headroom/image/compressor.py:154-164]().
*   **OCR Compatibility**: Supports both `rapidocr-onnxruntime` (tuple-based result) and `rapidocr` 3.x (dataclass-based result) to ensure compatibility across Python 3.10-3.13 [headroom/image/compressor.py:39-88]().
*   **Memory Management**: Heavyweight models can be explicitly released using `ImageCompressor.close()` or `MLModelRegistry.unload()`. On Linux, `trim_process_heap()` is used to return unused memory to the OS [headroom/image/compressor.py:166-172](), [headroom/onnx_runtime.py:109-123]().

---

**Sources:**
- `headroom/image/compressor.py:1-212`
- `headroom/image/trained_router.py:1-130`
- `headroom/image/onnx_router.py:1-181`
- `headroom/onnx_runtime.py:1-123`
- `headroom/models/ml_models.py:43-218`
- `headroom/relevance/embedding.py:1-123`
- `headroom/image/tile_optimizer.py:1-21`
- `tests/test_image_compression.py:40-110`

---

