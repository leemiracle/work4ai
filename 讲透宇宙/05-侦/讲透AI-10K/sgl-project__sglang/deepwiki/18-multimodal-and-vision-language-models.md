<!-- source: DeepWiki mcp.deepwiki.com · repo sgl-project/sglang · page 18 Multimodal and Vision-Language Models · fetched 2026-11-19 -->

# Multimodal and Vision-Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/sglang/srt/managers/multimodal_processor.py](python/sglang/srt/managers/multimodal_processor.py)
- [python/sglang/srt/models/qwen3_vl.py](python/sglang/srt/models/qwen3_vl.py)
- [python/sglang/srt/models/qwen3_vl_moe.py](python/sglang/srt/models/qwen3_vl_moe.py)
- [python/sglang/srt/multimodal/cache/__init__.py](python/sglang/srt/multimodal/cache/__init__.py)
- [python/sglang/srt/multimodal/cache/identity.py](python/sglang/srt/multimodal/cache/identity.py)
- [python/sglang/srt/multimodal/cache/preprocess_cache.py](python/sglang/srt/multimodal/cache/preprocess_cache.py)
- [python/sglang/srt/multimodal/media_io.py](python/sglang/srt/multimodal/media_io.py)
- [python/sglang/srt/multimodal/processors/base_processor.py](python/sglang/srt/multimodal/processors/base_processor.py)
- [python/sglang/srt/multimodal/processors/ernie45_vl.py](python/sglang/srt/multimodal/processors/ernie45_vl.py)
- [python/sglang/srt/multimodal/processors/hash_executor.py](python/sglang/srt/multimodal/processors/hash_executor.py)
- [python/sglang/srt/multimodal/processors/kimi_common.py](python/sglang/srt/multimodal/processors/kimi_common.py)
- [python/sglang/srt/multimodal/processors/kimi_k25.py](python/sglang/srt/multimodal/processors/kimi_k25.py)
- [python/sglang/srt/multimodal/processors/kimi_k3.py](python/sglang/srt/multimodal/processors/kimi_k3.py)
- [python/sglang/srt/multimodal/processors/llava.py](python/sglang/srt/multimodal/processors/llava.py)
- [python/sglang/srt/multimodal/processors/midashenglm.py](python/sglang/srt/multimodal/processors/midashenglm.py)
- [python/sglang/srt/multimodal/processors/moss_vl.py](python/sglang/srt/multimodal/processors/moss_vl.py)
- [python/sglang/srt/multimodal/processors/pixtral.py](python/sglang/srt/multimodal/processors/pixtral.py)
- [python/sglang/srt/multimodal/processors/qwen_vl.py](python/sglang/srt/multimodal/processors/qwen_vl.py)
- [python/sglang/srt/multimodal/processors/unlimited_ocr.py](python/sglang/srt/multimodal/processors/unlimited_ocr.py)
- [python/sglang/srt/multimodal/serving_preprocessing.py](python/sglang/srt/multimodal/serving_preprocessing.py)
- [python/sglang/srt/multimodal/transport/cuda_ipc.py](python/sglang/srt/multimodal/transport/cuda_ipc.py)
- [python/sglang/srt/multimodal/transport/feature_transport.py](python/sglang/srt/multimodal/transport/feature_transport.py)
- [python/sglang/srt/rust_server/multimodal.py](python/sglang/srt/rust_server/multimodal.py)
- [test/registered/unit/managers/test_mm_hashes.py](test/registered/unit/managers/test_mm_hashes.py)
- [test/registered/unit/managers/test_mm_process_config.py](test/registered/unit/managers/test_mm_process_config.py)
- [test/registered/unit/models/test_cosmos3_edge.py](test/registered/unit/models/test_cosmos3_edge.py)
- [test/registered/unit/models/test_kimi_k25.py](test/registered/unit/models/test_kimi_k25.py)
- [test/registered/unit/models/test_llava.py](test/registered/unit/models/test_llava.py)
- [test/registered/unit/models/test_llava_processor_pool.py](test/registered/unit/models/test_llava_processor_pool.py)
- [test/registered/unit/models/test_moss_vl_processor.py](test/registered/unit/models/test_moss_vl_processor.py)
- [test/registered/unit/models/test_qwen3_vl_feature_materialization.py](test/registered/unit/models/test_qwen3_vl_feature_materialization.py)
- [test/registered/unit/multimodal/test_base_processor_bad_input.py](test/registered/unit/multimodal/test_base_processor_bad_input.py)
- [test/registered/unit/multimodal/test_cuda_ipc_transport.py](test/registered/unit/multimodal/test_cuda_ipc_transport.py)
- [test/registered/unit/multimodal/test_feature_identity.py](test/registered/unit/multimodal/test_feature_identity.py)
- [test/registered/unit/multimodal/test_kimi_image_identity.py](test/registered/unit/multimodal/test_kimi_image_identity.py)
- [test/registered/unit/multimodal/test_media_artifact_processor.py](test/registered/unit/multimodal/test_media_artifact_processor.py)
- [test/registered/unit/multimodal/test_pixtral_processor.py](test/registered/unit/multimodal/test_pixtral_processor.py)
- [test/registered/unit/multimodal/test_precomputed_embedding_validation.py](test/registered/unit/multimodal/test_precomputed_embedding_validation.py)
- [test/registered/unit/multimodal/test_preprocess_cache.py](test/registered/unit/multimodal/test_preprocess_cache.py)
- [test/registered/unit/multimodal/test_processor_device_selection.py](test/registered/unit/multimodal/test_processor_device_selection.py)
- [test/registered/unit/multimodal/test_qwen_vl_preprocess_chunking.py](test/registered/unit/multimodal/test_qwen_vl_preprocess_chunking.py)
- [test/registered/vlm/test_token_id_retokenize_e2e.py](test/registered/vlm/test_token_id_retokenize_e2e.py)

</details>



## Purpose and scope

This parent page gives a high-level overview of SGLang’s vision-language model (VLM) support and multimodal request path. It connects model-side vision components to media preprocessing and feature transport, and points to child pages for implementation details. The processor output types include image, video, and audio data, while model implementations connect vision components to multimodal embedding utilities [python/sglang/srt/multimodal/processors/base_processor.py:63-107]() [python/sglang/srt/models/qwen3_vl.py:62-89]().

For details, see [Vision-Language Model Architecture](#18.1), [Multimodal Input Processing](#18.2), and [Supported Vision-Language Models](#18.3).

Sources: [python/sglang/srt/multimodal/processors/base_processor.py:63-107](), [python/sglang/srt/models/qwen3_vl.py:62-89]()

## Overview and high-level architecture

Multimodal requests add media preprocessing and model-specific visual processing to the language-model serving path. `BaseMultiModalProcessor` represents normalized processor output with text, optional token IDs, and image, video, and audio collections. Model-side utilities such as `general_mm_embed_routine` and `materialize_multimodal_features` connect those inputs to model execution [python/sglang/srt/multimodal/processors/base_processor.py:63-107]() [python/sglang/srt/models/qwen3_vl.py:62-89]().

The diagram links user-facing concepts to concrete code entities. It is a high-level map, not a complete request-lifecycle trace.

### Diagram: Multimodal request concepts mapped to code entities

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["PromptWithMedia"] --> B["PreprocessMedia"]
        B --> C["RunVLMInference"]
    end

    subgraph "Code Entity Space"
        D["BaseMultiModalProcessorOutput"] --> E["organize_results"]
        E --> F["Modality.IMAGE / VIDEO / AUDIO"]
        G["general_mm_embed_routine"] --> H["Qwen3VLForConditionalGeneration"]
        H --> I["VisionAttention"]
    end

    A --> D
    B --> E
    C --> G
    F --> G
```

Sources: [python/sglang/srt/multimodal/processors/base_processor.py:63-107](), [python/sglang/srt/models/qwen3_vl.py:32-39](), [python/sglang/srt/models/qwen3_vl.py:62-89]()

For the model structure and vision attention, see [Vision-Language Model Architecture](#18.1). For media preprocessing and feature flow, see [Multimodal Input Processing](#18.2).

Sources: [python/sglang/srt/multimodal/processors/base_processor.py:63-107](), [python/sglang/srt/models/qwen3_vl.py:32-39]()

## Vision-language model architecture

VLM implementations combine a vision encoder with model-specific components and a language model. For example, Qwen3-VL imports `VisionAttention`, defines vision patch embedding components, and uses multimodal embedding utilities; Kimi-K2.5 also uses `VisionAttention` in its encoder layers [python/sglang/srt/models/qwen3_vl.py:32-39]() [python/sglang/srt/models/qwen3_vl.py:176-181]() [python/sglang/srt/models/kimi_k25.py:28-31]().

The shared names in these implementations are useful entry points, but individual models may differ in vision tower, positional processing, and feature integration. For details, see [Vision-Language Model Architecture](#18.1).

Sources: [python/sglang/srt/models/qwen3_vl.py:32-39](), [python/sglang/srt/models/qwen3_vl.py:176-181](), [python/sglang/srt/models/kimi_k25.py:28-31]()

## Multimodal input processing

`BaseMultiModalProcessorOutput` groups text and optional media collections, and `organize_results()` labels image, video, and audio values with their corresponding `Modality`. Processor configuration can be provided by modality: unit tests cover `image`, `video`, and `audio` entries in `mm_process_config` and verify extraction into processor configuration [python/sglang/srt/multimodal/processors/base_processor.py:63-107]() [test/registered/unit/managers/test_mm_process_config.py:38-46]() [test/registered/unit/managers/test_mm_process_config.py:125-135]().

Feature transport is a separate concern from media decoding and model execution. The model path includes `materialize_multimodal_features`, and the transport tests exercise `CudaIpcTensorTransportProxy` reconstruction and cleanup through `MultimodalInputs.from_processor_output`. EVS and the details of encoding, transport, embedding merging, and image/video/audio handling belong in [Multimodal Input Processing](#18.2) [python/sglang/srt/models/qwen3_vl.py:77-89]() [test/registered/unit/models/test_qwen3_vl_feature_materialization.py:14-22]().

### Diagram: Media processing and feature handoff from natural language to code

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["ImageVideoAudioInput"] --> B["PreprocessAndEncode"]
        B --> C["SendFeaturesToInference"]
        C --> D["MergeMediaFeaturesWithPrompt"]
    end

    subgraph "Code Entity Space"
        E["BaseMultiModalProcessorOutput"] --> F["organize_results"]
        F --> G["Modality.IMAGE / VIDEO / AUDIO"]
        H["CudaIpcTensorTransportProxy"] --> I["MultimodalInputs.from_processor_output"]
        I --> J["materialize_multimodal_features"]
        J --> K["general_mm_embed_routine"]
    end

    A --> E
    C --> H
    D --> J
```

Sources: [python/sglang/srt/multimodal/processors/base_processor.py:63-107](), [python/sglang/srt/models/qwen3_vl.py:62-89](), [python/sglang/srt/models/qwen3_vl.py:77-89]()

For details, see [Multimodal Input Processing](#18.2).

Sources: [python/sglang/srt/multimodal/processors/base_processor.py:63-107](), [python/sglang/srt/models/qwen3_vl.py:62-89]()

## Supported vision-language models

The codebase includes implementations and processor integrations for several VLM families. Qwen-VL processor code imports Qwen2-VL, Qwen2.5-VL, Qwen3-VL, and additional conditional-generation model classes; Qwen3-VL and Qwen3-VL-MoE have dedicated model implementations. Kimi-K2.5 and Kimi-K3 are also represented in model and processor code [python/sglang/srt/multimodal/processors/qwen_vl.py:26-36]() [python/sglang/srt/models/qwen3_vl.py:15-16]() [python/sglang/srt/models/qwen3_vl_moe.py:1-37]() [python/sglang/srt/models/kimi_k25.py:27-31]() [python/sglang/srt/multimodal/processors/kimi_k3.py:24-27]().

The available file excerpts also identify InternS2-Mobius as a model implementation and show it referenced by the Qwen-VL processor module. This parent page does not attempt to provide a complete support matrix; see [Supported Vision-Language Models](#18.3) for the model-by-model reference [python/sglang/srt/models/interns2_mobius.py:1-2]() [python/sglang/srt/multimodal/processors/qwen_vl.py:22-25]().

Sources: [python/sglang/srt/multimodal/processors/qwen_vl.py:26-36](), [python/sglang/srt/models/qwen3_vl.py:15-16](), [python/sglang/srt/models/qwen3_vl_moe.py:1-37](), [python/sglang/srt/models/kimi_k25.py:27-31](), [python/sglang/srt/multimodal/processors/kimi_k3.py:24-27](), [python/sglang/srt/models/interns2_mobius.py:1-2]()

## Further reading

- [Vision-Language Model Architecture](#18.1) — VLM architecture, vision towers, multimodal projectors, and vision attention backends.
- [Multimodal Input Processing](#18.2) — `base_processor`, media encoding, feature transport, embedding merging, and EVS.
- [Supported Vision-Language Models](#18.3) — Supported multimodal model families and their integrations.

Sources: [python/sglang/srt/multimodal/processors/base_processor.py:63-107](), [python/sglang/srt/models/qwen3_vl.py:32-39](), [python/sglang/srt/multimodal/processors/qwen_vl.py:26-36]()

---

