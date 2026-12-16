<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/FunASR · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_zh.md](README_zh.md)
- [docs/images/wechat.png](docs/images/wechat.png)
- [docs/vllm_guide.md](docs/vllm_guide.md)
- [docs/vllm_guide_zh.md](docs/vllm_guide_zh.md)
- [docs/vllm_guide_zh_v2.md](docs/vllm_guide_zh_v2.md)
- [examples/industrial_data_pretraining/fun_asr_nano/docs/finetune.md](examples/industrial_data_pretraining/fun_asr_nano/docs/finetune.md)
- [examples/industrial_data_pretraining/fun_asr_nano/docs/finetune_zh.md](examples/industrial_data_pretraining/fun_asr_nano/docs/finetune_zh.md)
- [examples/industrial_data_pretraining/fun_asr_nano/docs/fintune_zh.md](examples/industrial_data_pretraining/fun_asr_nano/docs/fintune_zh.md)
- [examples/industrial_data_pretraining/fun_asr_nano/lora_finetune.sh](examples/industrial_data_pretraining/fun_asr_nano/lora_finetune.sh)
- [examples/industrial_data_pretraining/sense_voice/demo.py](examples/industrial_data_pretraining/sense_voice/demo.py)
- [funasr/auto/auto_model.py](funasr/auto/auto_model.py)
- [funasr/bin/train.py](funasr/bin/train.py)
- [funasr/bin/train_ds.py](funasr/bin/train_ds.py)
- [funasr/datasets/audio_datasets/espnet_samplers.py](funasr/datasets/audio_datasets/espnet_samplers.py)
- [funasr/datasets/audio_datasets/index_ds.py](funasr/datasets/audio_datasets/index_ds.py)
- [funasr/datasets/audio_datasets/samplers.py](funasr/datasets/audio_datasets/samplers.py)
- [funasr/datasets/audio_datasets/scp2len.py](funasr/datasets/audio_datasets/scp2len.py)
- [funasr/datasets/audio_datasets/update_jsonl.py](funasr/datasets/audio_datasets/update_jsonl.py)
- [funasr/datasets/dataloader_entry.py](funasr/datasets/dataloader_entry.py)
- [funasr/datasets/sense_voice_datasets/datasets.py](funasr/datasets/sense_voice_datasets/datasets.py)
- [funasr/models/bicif_paraformer/model.py](funasr/models/bicif_paraformer/model.py)
- [funasr/models/contextual_paraformer/model.py](funasr/models/contextual_paraformer/model.py)
- [funasr/models/ct_transformer/model.py](funasr/models/ct_transformer/model.py)
- [funasr/models/ct_transformer/utils.py](funasr/models/ct_transformer/utils.py)
- [funasr/models/fsmn_vad_streaming/model.py](funasr/models/fsmn_vad_streaming/model.py)
- [funasr/models/language_model/rnn/decoders.py](funasr/models/language_model/rnn/decoders.py)
- [funasr/models/monotonic_aligner/model.py](funasr/models/monotonic_aligner/model.py)
- [funasr/models/paraformer/model.py](funasr/models/paraformer/model.py)
- [funasr/models/paraformer_streaming/model.py](funasr/models/paraformer_streaming/model.py)
- [funasr/models/seaco_paraformer/model.py](funasr/models/seaco_paraformer/model.py)
- [funasr/models/sense_voice/model.py](funasr/models/sense_voice/model.py)
- [funasr/models/sense_voice/utils/ctc_alignment.py](funasr/models/sense_voice/utils/ctc_alignment.py)
- [funasr/models/transducer/model.py](funasr/models/transducer/model.py)
- [funasr/models/transformer/model.py](funasr/models/transformer/model.py)
- [funasr/models/whisper_lid/model.py](funasr/models/whisper_lid/model.py)
- [funasr/tokenizer/sentencepiece_tokenizer.py](funasr/tokenizer/sentencepiece_tokenizer.py)
- [funasr/train_utils/average_nbest_models.py](funasr/train_utils/average_nbest_models.py)
- [funasr/train_utils/load_pretrained_model.py](funasr/train_utils/load_pretrained_model.py)
- [funasr/train_utils/trainer.py](funasr/train_utils/trainer.py)
- [funasr/train_utils/trainer_ds.py](funasr/train_utils/trainer_ds.py)
- [funasr/utils/misc.py](funasr/utils/misc.py)
- [funasr/utils/postprocess_utils.py](funasr/utils/postprocess_utils.py)
- [funasr/version.txt](funasr/version.txt)
- [runtime/docs/SDK_advanced_guide_offline.md](runtime/docs/SDK_advanced_guide_offline.md)
- [runtime/docs/SDK_advanced_guide_offline_en.md](runtime/docs/SDK_advanced_guide_offline_en.md)
- [runtime/docs/SDK_advanced_guide_offline_en_zh.md](runtime/docs/SDK_advanced_guide_offline_en_zh.md)
- [runtime/docs/SDK_advanced_guide_offline_gpu.md](runtime/docs/SDK_advanced_guide_offline_gpu.md)
- [runtime/docs/SDK_advanced_guide_offline_gpu_zh.md](runtime/docs/SDK_advanced_guide_offline_gpu_zh.md)
- [runtime/docs/SDK_advanced_guide_offline_zh.md](runtime/docs/SDK_advanced_guide_offline_zh.md)
- [runtime/docs/SDK_advanced_guide_online.md](runtime/docs/SDK_advanced_guide_online.md)
- [runtime/docs/SDK_advanced_guide_online_zh.md](runtime/docs/SDK_advanced_guide_online_zh.md)
- [runtime/readme.md](runtime/readme.md)
- [runtime/readme_cn.md](runtime/readme_cn.md)
- [setup.py](setup.py)
- [tests/test_docs_funasr_install_commands.py](tests/test_docs_funasr_install_commands.py)
- [tests/test_fun_asr_nano_lora_injection.py](tests/test_fun_asr_nano_lora_injection.py)
- [tests/test_punc_model_none.py](tests/test_punc_model_none.py)
- [tests/test_pypi_metadata.py](tests/test_pypi_metadata.py)
- [tests/test_release_package_data.py](tests/test_release_package_data.py)
- [tests/test_release_version_contract.py](tests/test_release_version_contract.py)
- [tests/test_train_ds_distributed_config.py](tests/test_train_ds_distributed_config.py)
- [tests/test_trainer_ds_unvalidated_ckpt.py](tests/test_trainer_ds_unvalidated_ckpt.py)
- [tests/test_vllm_model_source_docs.py](tests/test_vllm_model_source_docs.py)

</details>



This page provides definitions for codebase-specific terms, domain concepts, and architectural patterns found within the FunASR toolkit. It is intended to help onboarding engineers navigate the technical jargon and implementation details of the repository.

## Core Architectural Terms

### AutoModel
The primary entry point for users to interact with the FunASR toolkit. It provides a high-level interface for model loading, inference, and pipeline management.
*   **Implementation**: `AutoModel` acts as a factory and manager, handling the downloading of models from various hubs (ModelScope, HuggingFace) and orchestrating sub-models like VAD and Punctuation. It supports loading from local paths or remote URLs.
*   **Code Pointers**:
    *   Class definition: [funasr/auto/auto_model.py:182-184]()
    *   Inference logic: [funasr/auto/auto_model.py:228-230]()
    *   Data iterator preparation: [funasr/auto/auto_model.py:111-179]()
    *   Rich Transcription Post-processing: [funasr/utils/postprocess_utils.py:1-50]()

### Tables Registry
A central registration system used to decouple the toolkit's core logic from specific model implementations. It allows for dynamic lookup of classes (models, frontends, tokenizers) based on configuration strings.
*   **Implementation**: Uses decorators to register classes into a global dictionary. Errors during import are tracked to provide debugging information if a component fails to load.
*   **Code Pointers**:
    *   Registry logic: [funasr/register.py:1-20]()
    *   Unregistered component error formatting: [funasr/auto/auto_model.py:66-101]()
    *   Printing registered components: [funasr/bin/train.py:78-78]()

## ASR Domain Concepts

### CIF (Continuous Integrate-and-Fire)
A mechanism used in non-autoregressive models (like Paraformer) to predict the number of output tokens and their locations from speech frames by integrating acoustic information.
*   **Implementation**: It integrates frame-level weights (`alphas`) until a threshold is reached, signaling a "fire" (a token boundary).
*   **Code Pointers**:
    *   CIF calculation without hidden states: [funasr/utils/timestamp_tools.py:11-34]()
    *   Standard LFR6 timestamp prediction: [funasr/utils/timestamp_tools.py:37-122]()

### vLLM Inference Engine
An integration that splits LLM-based ASR models (like Fun-ASR-Nano or GLM-ASR-Nano) into a PyTorch encoder stage and a vLLM decoding stage for massive throughput gains.
*   **Implementation**: Uses PagedAttention and continuous batching to achieve up to 340x speedup compared to standard PyTorch `generate()`.
*   **Code Pointers**:
    *   Architecture documentation: [docs/vllm_guide.md:102-143]()
    *   Supported models list: [docs/vllm_guide.md:52-95]()
    *   AutoModelVLLM Class: [funasr/auto/auto_model_vllm.py:1-100]()

### VAD (Voice Activity Detection)
The process of detecting the presence or absence of human speech. FunASR typically uses FSMN-VAD which supports both streaming and non-streaming modes with dynamic silence thresholds.
*   **Implementation**: Uses a state machine to track speech segments and silences.
*   **Code Pointers**:
    *   VAD State Machine: [funasr/models/fsmn_vad_streaming/model.py:44-48]()
    *   Silence Schedules: [funasr/models/fsmn_vad_streaming/model.py:23-41]()
    *   Merging VAD segments: [funasr/auto/auto_model.py:27-27]()

## Training & Infrastructure

### DDP vs. FSDP vs. DeepSpeed
*   **DDP (Distributed Data Parallel)**: Standard PyTorch data parallelism where the model is replicated across GPUs. [funasr/bin/train.py:130-138]()
*   **FSDP (Fully Sharded Data Parallel)**: Memory-efficient strategy sharding model parameters and gradients. Includes custom auto-wrap policies. [funasr/bin/train.py:139-170]()
*   **DeepSpeed**: Integrated for large-scale training with specialized `Trainer` logic for sharded states. [funasr/train_utils/trainer_ds.py:158-170]()

### Trainer
The core class managing the training loop, including epoch iteration, gradient accumulation, and checkpoint management.
*   **Implementation**: Handles mixed precision (FP16/BF16) via `autocast` and manages N-best model averaging.
*   **Code Pointers**:
    *   Standard Trainer: [funasr/train_utils/trainer.py:39-147]()
    *   DeepSpeed Trainer: [funasr/train_utils/trainer_ds.py:45-170]()
    *   Checkpoint saving: [funasr/train_utils/trainer.py:148-182]()

## Code Entity Space Mapping

### Natural Language to Code Entity Mapping (Inference)

The following diagram maps high-level inference concepts to their corresponding code entities within the `funasr` package.

**Diagram: Inference Pipeline Mapping**
```mermaid
graph TD
    "Audio Input" -->|"prepare_data_iterator()"| B["funasr/auto/auto_model.py"]
    B -->|"AutoModel.inference()"| C["Model Pipeline"]
    subgraph "Model Pipeline"
        C --> D["FSMN-VAD (vad_model)"]
        D --> E["Paraformer/SenseVoice (model)"]
        E --> F["CT-Transformer (punc_model)"]
    end
    F --> G["timestamp_sentence()"]
    G -->|"Transcription Output"| H["Final Result"]

    style B stroke-width:2px
    style G stroke-width:2px
```
**Sources**: [funasr/auto/auto_model.py:111-182](), [funasr/utils/timestamp_tools.py:125-130]()

### Natural Language to Code Entity Mapping (Training)

The following diagram maps the training workflow to the specific classes and functions responsible for execution.

**Diagram: Training Infrastructure Mapping**
```mermaid
graph LR
    "Config (Hydra)" --> A["funasr/bin/train.py:main_hydra"]
    A --> B["funasr/auto/auto_model.py:AutoModel"]
    B --> C["funasr/train_utils/trainer.py:Trainer"]
    
    subgraph "Trainer Execution"
        C --> D["Trainer.train_epoch()"]
        D --> E["Trainer.save_checkpoint()"]
        E --> F["average_checkpoints()"]
    end

    style A stroke-width:2px
    style C stroke-width:2px
    style F stroke-width:2px
```
**Sources**: [funasr/bin/train.py:41-90](), [funasr/train_utils/trainer.py:38-143](), [funasr/train_utils/average_nbest_models.py:25-25]()

## Glossary Table

| Term | Definition | Primary Code Location |
| :--- | :--- | :--- |
| **Frontend** | Handles audio feature extraction (e.g., Fbank). | [funasr/auto/auto_model.py:105-105]() |
| **Tokenizer** | Converts text to subword units or IDs. | [funasr/tokenizer/sentencepiece_tokenizer.py:1-10]() |
| **LFR** | Low Frame Rate; technique to reduce temporal resolution for efficiency. | [funasr/utils/timestamp_tools.py:37-37]() |
| **CMVN** | Cepstral Mean and Variance Normalization for acoustic features. | [funasr/auto/auto_model.py:33-33]() |
| **SeACo** | Semantic-Aware Contextual Paraformer for hotword biasing. | [funasr/models/seaco_paraformer/model.py:49-58]() |
| **LoRA** | Low-Rank Adaptation; marks only LoRA layers as trainable. | [funasr/bin/train.py:122-126]() |
| **SCP** | Kaldi-style file format mapping IDs to audio paths. | [funasr/auto/auto_model.py:115-115]() |
| **JSONL** | Newline-delimited JSON for structured dataset storage. | [funasr/auto/auto_model.py:131-134]() |
| **SANM** | Self-Attention Network with FSMN memory block. | [funasr/models/sense_voice/model.py:99-146]() |

**Sources**: [funasr/auto/auto_model.py:1-182](), [funasr/bin/train.py:1-130](), [funasr/utils/timestamp_tools.py:37-122](), [funasr/models/seaco_paraformer/model.py:49-120](), [funasr/models/sense_voice/model.py:99-146]()