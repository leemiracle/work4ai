<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/LlamaFactory · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [scripts/vllm_infer.py](scripts/vllm_infer.py)
- [src/llamafactory/chat/hf_engine.py](src/llamafactory/chat/hf_engine.py)
- [src/llamafactory/chat/sglang_engine.py](src/llamafactory/chat/sglang_engine.py)
- [src/llamafactory/chat/vllm_engine.py](src/llamafactory/chat/vllm_engine.py)
- [src/llamafactory/data/collator.py](src/llamafactory/data/collator.py)
- [src/llamafactory/data/mm_plugin.py](src/llamafactory/data/mm_plugin.py)
- [src/llamafactory/data/template.py](src/llamafactory/data/template.py)
- [src/llamafactory/extras/constants.py](src/llamafactory/extras/constants.py)
- [src/llamafactory/extras/packages.py](src/llamafactory/extras/packages.py)
- [src/llamafactory/hparams/finetuning_args.py](src/llamafactory/hparams/finetuning_args.py)
- [src/llamafactory/hparams/generating_args.py](src/llamafactory/hparams/generating_args.py)
- [src/llamafactory/hparams/training_args.py](src/llamafactory/hparams/training_args.py)
- [src/llamafactory/model/adapter.py](src/llamafactory/model/adapter.py)
- [src/llamafactory/model/model_utils/attention.py](src/llamafactory/model/model_utils/attention.py)
- [src/llamafactory/model/model_utils/liger_kernel.py](src/llamafactory/model/model_utils/liger_kernel.py)
- [src/llamafactory/model/model_utils/misc.py](src/llamafactory/model/model_utils/misc.py)
- [src/llamafactory/model/model_utils/moe.py](src/llamafactory/model/model_utils/moe.py)
- [src/llamafactory/model/model_utils/quantization.py](src/llamafactory/model/model_utils/quantization.py)
- [src/llamafactory/model/model_utils/unsloth.py](src/llamafactory/model/model_utils/unsloth.py)
- [src/llamafactory/model/model_utils/visual.py](src/llamafactory/model/model_utils/visual.py)
- [src/llamafactory/train/callbacks.py](src/llamafactory/train/callbacks.py)
- [src/llamafactory/train/trainer_utils.py](src/llamafactory/train/trainer_utils.py)
- [src/llamafactory/train/tuner.py](src/llamafactory/train/tuner.py)
- [src/llamafactory/v1/config/training_args.py](src/llamafactory/v1/config/training_args.py)
- [src/llamafactory/v1/core/base_trainer.py](src/llamafactory/v1/core/base_trainer.py)
- [src/llamafactory/v1/core/utils/batching.py](src/llamafactory/v1/core/utils/batching.py)
- [src/llamafactory/v1/plugins/trainer_plugins/distributed/deepspeed.py](src/llamafactory/v1/plugins/trainer_plugins/distributed/deepspeed.py)
- [src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py](src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py)
- [src/llamafactory/v1/plugins/trainer_plugins/distributed/hub.py](src/llamafactory/v1/plugins/trainer_plugins/distributed/hub.py)
- [tests/data/test_mm_plugin.py](tests/data/test_mm_plugin.py)
- [tests/e2e/test_sglang.py](tests/e2e/test_sglang.py)

</details>



This page provides definitions for codebase-specific terminology, domain concepts, and technical jargon used within the LlamaFactory framework. It serves as a reference for onboarding engineers to understand how high-level machine learning concepts map to specific code entities.

## 1. Core Architecture Concepts

### V0 vs. V1 Architecture
LlamaFactory maintains two parallel architectures. **V0** is the stable, `transformers.Trainer`-based implementation. **V1** is an experimental, plugin-based architecture designed for higher performance and flexibility.
*   **V0 Entry Point:** `src/llamafactory/train/tuner.py` [src/llamafactory/train/tuner.py:28-31]()
*   **V1 Entry Point:** `src/llamafactory/v1/core/base_trainer.py` [src/llamafactory/v1/core/base_trainer.py:1-10]()
*   **Switch:** Controlled by the `USE_V1` environment variable.

### Training Stages
The framework categorizes training tasks into discrete "Stages," each mapped to specific data flows and loss functions.
*   **PT (Pre-Training):** Continuous pre-training on raw text.
*   **SFT (Supervised Fine-Tuning):** Instruction tuning using query-response pairs.
*   **RM (Reward Modeling):** Training a scalar reward model on preference data.
*   **PPO/DPO/KTO/ORPO:** Various Reinforcement Learning from Human Feedback (RLHF) or direct preference optimization algorithms.
*   **Code Pointer:** Defined in `TRAINING_STAGES` [src/llamafactory/extras/constants.py:108-115]().

## 2. Data Pipeline Terminology

### Template
A `Template` object manages the transformation of raw conversation history (messages) into model-specific token sequences, including system prompts, roles (User/Assistant), and special tokens (BOS/EOS).
*   **Implementation:** `src/llamafactory/data/template.py` [src/llamafactory/data/template.py:41-58]()
*   **Key Function:** `encode_oneturn` and `encode_multiturn` [src/llamafactory/data/template.py:60-86]().

### MMPlugin (Multi-Modal Plugin)
A system for handling non-text modalities (Image, Video, Audio). It manages token replacement (e.g., `<image>` placeholders) and interacts with `ProcessorMixin` to prepare vision/audio features.
*   **Base Class:** `BasePlugin` in `src/llamafactory/data/mm_plugin.py` [src/llamafactory/data/mm_plugin.py:188-190]().
*   **Supported Modalities:** Defined via `image_token`, `video_token`, and `audio_token` [src/llamafactory/data/mm_plugin.py:141-143]().

### Data Entity Relationship Diagram
This diagram illustrates how raw data is transformed into training-ready tensors.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["dataset_info.json"] -- "Defines" --> B["Raw Dataset (JSON/CSV)"]
        B -- "Parsed by" --> C["DataArguments"]
    end

    subgraph "Code Entity Space"
        C -- "Loads" --> D["get_template_and_fix_tokenizer"]
        D -- "Returns" --> E["Template Class"]
        E -- "Uses" --> F["MMPlugin"]
        F -- "Processes" --> G["MultiModalDataCollator"]
    end

    subgraph "Tensor Space"
        G -- "Outputs" --> H["input_ids"]
        G -- "Outputs" --> I["pixel_values / audio_features"]
        G -- "Outputs" --> J["position_ids (mRoPE)"]
    end
```
**Sources:** [src/llamafactory/extras/constants.py:37-48](), [src/llamafactory/data/template.py:41-58](), [src/llamafactory/data/collator.py:137-145]().

## 3. Model & Training Jargon

### Adapter Methods
Techniques for Parameter-Efficient Fine-Tuning (PEFT).
*   **LoRA (Low-Rank Adaptation):** Injecting trainable rank decomposition matrices.
*   **QLoRA:** LoRA applied to quantized (4-bit) base models.
*   **OFT (Orthogonal Fine-Tuning):** Adapting models via orthogonal transformations.
*   **Code Pointer:** `METHODS` and `PEFT_METHODS` [src/llamafactory/extras/constants.py:76-96]().

### mRoPE (Multimodal Rotary Positional Embedding)
A specialized positional encoding for models like Qwen2-VL that handle 2D (image) or 3D (video) spatial data by calculating grid-based RoPE indices.
*   **Supported Models:** `MROPE_MODELS` [src/llamafactory/extras/constants.py:80-92]().
*   **Logic:** Calculated in `_compute_rope_position_ids` within the collator [src/llamafactory/data/collator.py:160-175]().

### Value Head (v_head)
An auxiliary linear layer added on top of the language model to output a scalar value, primarily used in Reward Modeling (RM) and PPO.
*   **Weights Name:** `value_head.bin` [src/llamafactory/extras/constants.py:125-127]().
*   **Initialization:** Handled by `load_valuehead_params` [src/llamafactory/train/trainer_utils.py:40]().

## 4. Configuration & Infrastructure

### Argument Classes
LlamaFactory uses `HfArgumentParser` to manage configuration across five main categories:
1.  **ModelArguments:** Model paths, quantization settings, and adapter configs [src/llamafactory/hparams/parser.py:41]().
2.  **DataArguments:** Dataset names, preprocessing options, and template selection [src/llamafactory/hparams/parser.py:37]().
3.  **TrainingArguments:** Batch size, learning rate, and distributed training settings [src/llamafactory/hparams/parser.py:42]().
4.  **FinetuningArguments:** Specific algorithm parameters (LoRA rank, RLHF hyperparameters) [src/llamafactory/hparams/parser.py:39]().
5.  **GeneratingArguments:** Inference parameters (top_p, temperature) [src/llamafactory/hparams/parser.py:40]().

### Inference Engines
The framework supports multiple backends for chat and evaluation:
*   **HuggingFace (HF):** Standard transformers-based generation [src/llamafactory/extras/constants.py:139]().
*   **vLLM:** High-throughput serving using PagedAttention [src/llamafactory/chat/vllm_engine.py:46-54]().
*   **SGLang:** Optimized engine for complex prompting workflows [src/llamafactory/extras/constants.py:141]().

### Inference Flow Diagram
Mapping high-level "Chat" requests to internal engine entities.

```mermaid
graph LR
    subgraph "User Interface"
        UI["llamafactory-cli chat"] -- "Calls" --> CM["ChatModel"]
    end

    subgraph "Engine Orchestration"
        CM -- "Instantiates" --> BE["BaseEngine"]
        BE -- "Branch" --> VLLM["VllmEngine"]
        BE -- "Branch" --> HF["HfEngine"]
    end

    subgraph "Engine Components"
        VLLM -- "Loads" --> T["Tokenizer"]
        VLLM -- "Uses" --> TMP["Template"]
        VLLM -- "Initializes" --> AE["AsyncLLMEngine"]
        AE -- "Processes" --> LI["LoRARequest"]
    end
```
**Sources:** [src/llamafactory/chat/chat_model.py:1-10](), [src/llamafactory/chat/base_engine.py:30](), [src/llamafactory/chat/vllm_engine.py:46-110]().

## 5. Miscellaneous Terms

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **DummyOptimizer** | A placeholder optimizer used when gradients are managed by external kernels (e.g., GaLore, APOLLO). | `src/llamafactory/train/trainer_utils.py:68-70` |
| **Liger Kernel** | A collection of Triton-based kernels for memory-efficient training of LLMs. | `src/llamafactory/model/model_utils/liger_kernel.py` |
| **CompositeModel** | A registry for multimodal models that identifies which sub-modules are projectors, vision towers, or language models. | `src/llamafactory/model/model_utils/visual.py:40-46` |
| **Ignore Index** | The label value (usually -100) used to mask specific tokens from loss calculation. | `src/llamafactory/extras/constants.py:50` |
| **Stop Words** | Tokens that signal the end of generation, defined per model template. | `src/llamafactory/data/template.py:50` |
| **Neat Packing** | An optimization in the data pipeline to pack multiple sequences into a single training sample without cross-contamination using attention masks. | `src/llamafactory/data/collator.py:93-133` |

**Sources:** [src/llamafactory/train/trainer_utils.py:68-86](), [src/llamafactory/model/model_utils/visual.py:40-65](), [src/llamafactory/extras/constants.py:50-130](), [src/llamafactory/data/collator.py:93-133]().