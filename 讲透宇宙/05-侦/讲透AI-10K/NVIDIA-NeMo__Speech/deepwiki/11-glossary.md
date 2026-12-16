<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Speech · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/asr/asr_checkpoints.rst](docs/source/asr/asr_checkpoints.rst)
- [docs/source/asr/featured_models.rst](docs/source/asr/featured_models.rst)
- [docs/source/asr/intro.rst](docs/source/asr/intro.rst)
- [docs/source/core/core.rst](docs/source/core/core.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/speechlm2/intro.rst](docs/source/speechlm2/intro.rst)
- [docs/source/speechlm2/nemotron_transcribe.rst](docs/source/speechlm2/nemotron_transcribe.rst)
- [docs/source/speechlm2/vllm_serving.rst](docs/source/speechlm2/vllm_serving.rst)
- [docs/source/starthere/choosing_a_model.rst](docs/source/starthere/choosing_a_model.rst)
- [docs/source/starthere/ten_minutes.rst](docs/source/starthere/ten_minutes.rst)
- [examples/asr/conf/asr_streaming_inference/cache_aware_rnnt.yaml](examples/asr/conf/asr_streaming_inference/cache_aware_rnnt.yaml)
- [examples/tts/easy_magpietts.py](examples/tts/easy_magpietts.py)
- [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py](nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py)
- [nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py](nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py)
- [nemo/collections/asr/parts/submodules/rnnt_beam_decoding.py](nemo/collections/asr/parts/submodules/rnnt_beam_decoding.py)
- [nemo/collections/tts/data/text_to_speech_dataset_lhotse_multiturn.py](nemo/collections/tts/data/text_to_speech_dataset_lhotse_multiturn.py)
- [nemo/collections/tts/g2p/models/ctc.py](nemo/collections/tts/g2p/models/ctc.py)
- [nemo/collections/tts/models/easy_magpietts.py](nemo/collections/tts/models/easy_magpietts.py)
- [nemo/collections/tts/models/easy_magpietts_cfg_distillation.py](nemo/collections/tts/models/easy_magpietts_cfg_distillation.py)
- [nemo/collections/tts/models/easy_magpietts_inference.py](nemo/collections/tts/models/easy_magpietts_inference.py)
- [nemo/collections/tts/models/easy_magpietts_preference_optimization.py](nemo/collections/tts/models/easy_magpietts_preference_optimization.py)
- [nemo/collections/tts/modules/utmosv2.py](nemo/collections/tts/modules/utmosv2.py)
- [nemo/collections/tts/parts/utils/reward_asr.py](nemo/collections/tts/parts/utils/reward_asr.py)
- [nemo/core/classes/modelPT.py](nemo/core/classes/modelPT.py)
- [nemo/core/connectors/save_restore_connector.py](nemo/core/connectors/save_restore_connector.py)
- [scripts/tts/reward_asr_worker.py](scripts/tts/reward_asr_worker.py)
- [tests/collections/asr/inference/test_cache_aware_rnnt_state.py](tests/collections/asr/inference/test_cache_aware_rnnt_state.py)
- [tests/collections/asr/test_asr_hybrid_rnnt_ctc_model_char.py](tests/collections/asr/test_asr_hybrid_rnnt_ctc_model_char.py)
- [tests/collections/asr/test_asr_rnnt_encdec_model.py](tests/collections/asr/test_asr_rnnt_encdec_model.py)
- [tests/collections/tts/data/test_magpietts_dataset_lhotse.py](tests/collections/tts/data/test_magpietts_dataset_lhotse.py)
- [tests/core/test_artifact_paths.py](tests/core/test_artifact_paths.py)
- [tests/core/test_g2p_artifact_compatibility.py](tests/core/test_g2p_artifact_compatibility.py)
- [tests/core/test_restored_artifacts.py](tests/core/test_restored_artifacts.py)
- [tests/core/test_save_restore.py](tests/core/test_save_restore.py)
- [tests/functional_tests/L2_TTS_Fast_dev_runs_EasyMagpietts_OnlinePO.sh](tests/functional_tests/L2_TTS_Fast_dev_runs_EasyMagpietts_OnlinePO.sh)

</details>



This page provides definitions and technical implementation details for codebase-specific terms, abbreviations, and domain concepts within the NVIDIA NeMo Speech repository. It serves as a reference for onboarding engineers to understand how abstract concepts map to specific classes, data structures, and runtime workflows.

## Core Framework Concepts

### ModelPT
The fundamental base class for all NeMo models. It inherits from `lightning.pytorch.LightningModule` and provides a unified interface for model lifecycle management, including configuration handling via Hydra/OmegaConf, artifact registration, and save/restore functionality [nemo/core/classes/modelPT.py:60-140]().

*   **Implementation**: `ModelPT` wraps the PyTorch Lightning training logic and adds NeMo-specific methods for handling `.nemo` archives [nemo/core/classes/modelPT.py:60-140]().
*   **Key Functionality**: It manages `setup_training_data`, `setup_validation_data`, and `setup_test_data` which are automatically called during initialization unless deferred [nemo/core/classes/modelPT.py:165-172]().

### SaveRestoreConnector
The internal component responsible for serializing and deserializing NeMo models into `.nemo` archives (tarballs containing `model_config.yaml`, `model_weights.ckpt`, and supplementary artifacts) [nemo/core/connectors/save_restore_connector.py:44-82]().

*   **Implementation**: Defined in `nemo.core.connectors.save_restore_connector.SaveRestoreConnector` [nemo/core/connectors/save_restore_connector.py:44-51]().
*   **Key Functions**: `save_to` packs model states and configurations [nemo/core/connectors/save_restore_connector.py:64-108](); `load_config_and_state_dict` restores them [nemo/core/connectors/save_restore_connector.py:109-141]().

Sources: [nemo/core/classes/modelPT.py:60-172](), [nemo/core/connectors/save_restore_connector.py:44-141]()

---

## ASR Domain Terms

### CTC (Connectionist Temporal Classification)
A loss function and decoding strategy used for sequence mapping where the alignment between input and output is unknown.

*   **Code Entity**: `EncDecCTCModel` and `EncDecCTCModelBPE`.
*   **Decoding**: Managed by `CTCDecoding` or subword-aware decoders.

### CacheAwareRNNTPipeline
An inference pipeline designed for streaming RNN-T models that maintains acoustic and feature caches across chunked inputs.

*   **Implementation**: `CacheAwareRNNTPipeline` in `nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py` [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py:64-95]().
*   **Key Attributes**: Coordinates wrapper objects like `CacheAwareRNNTInferenceWrapper`, greedy/beam decoders, and endpointing modules [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py:67-94]().

Sources: [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py:64-95]()

---

## TTS Domain Terms

### EasyMagpieTTSModel
An advanced decoder-only text-to-speech model supporting multi-mode training, phoneme prediction, and parallel audio codebooks [nemo/collections/tts/models/easy_magpietts.py:109-137]().

*   **Implementation**: Subclasses `EasyMagpieTTSInferenceModel` in `nemo/collections/tts/models/easy_magpietts.py` [nemo/collections/tts/models/easy_magpietts.py:109-116]().
*   **Key Parameters**: Manages phoneme corruption probabilities, loss weights, and feature masking [nemo/collections/tts/models/easy_magpietts.py:121-137]().

### EasyMagpieTTSModelOnlinePO
An online preference optimization model implementing GRPO (Group Relative Policy Optimization) and DR-GRPO for TTS trajectory alignment [nemo/collections/tts/models/easy_magpietts_preference_optimization.py:112-132]().

*   **Implementation**: `EasyMagpieTTSModelOnlinePO` in `nemo/collections/tts/models/easy_magpietts_preference_optimization.py` [nemo/collections/tts/models/easy_magpietts_preference_optimization.py:112-123]().
*   **Role**: Samples multiple generations per prompt, computes rewards via ASR/UTMOSv2 routers, calculates group-normalized advantages, and optimizes policy outputs [nemo/collections/tts/models/easy_magpietts_preference_optimization.py:116-122]().

Sources: [nemo/collections/tts/models/easy_magpietts.py:109-137](), [nemo/collections/tts/models/easy_magpietts_preference_optimization.py:112-132]()

---

## System Architecture Diagrams

### Diagram 1: Natural Language Space to Code Entity Space — Training Initialization
This diagram maps abstract training requirements to concrete NeMo classes and functions during model instantiation.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["Training YAML Config"]
        NL2["Audio Dataset Manifest"]
        NL3["PyTorch Lightning Trainer"]
    end

    subgraph "CodeEntitySpace"
        NL1 -->|"Loaded as"| CE1["OmegaConf DictConfig"]
        CE1 -->|"Passed to"| CE2["ModelPT.__init__"]
        NL3 -->|"Managed by"| CE2
        CE2 -->|"Invokes"| CE3["setup_training_data"]
        CE3 -->|"Instantiates"| CE4["DataLoader"]
        CE4 -->|"Wraps Cuts"| CE5["MagpieTTSLhotseMultiturnDataset"]
    end
```
Sources: [nemo/core/classes/modelPT.py:65-142](), [nemo/core/classes/modelPT.py:165-172](), [nemo/collections/tts/data/text_to_speech_dataset_lhotse_multiturn.py:82-140]()

### Diagram 2: Natural Language Space to Code Entity Space — Preference Optimization Pipeline
This diagram connects high-level reinforcement learning objectives for TTS to the online preference optimization codebase modules.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RN1["Prompt Input"]
        RN2["Generated Audio Rollouts"]
        RN3["Reward Scoring (CER / UTMOSv2)"]
    end

    subgraph "CodeEntitySpace"
        RN1 -->|"Processed by"| RC1["EasyMagpieTTSModelOnlinePO"]
        RC1 -->|"Generates via"| RC2["_reference_model"]
        RN2 -->|"Evaluated via"| RC3["RewardASRRouter"]
        RN3 -->|"Computes Advantages"| RC4["training_step"]
    end
```
Sources: [nemo/collections/tts/models/easy_magpietts_preference_optimization.py:112-157]()

---

## Key Terms Table

| Term | Definition | Relevant Code Pointers |
| :--- | :--- | :--- |
| **Manifest** | A JSONL file where each line represents a sample with audio paths, text, and metadata. | [nemo/collections/asr/inference/streaming/framing/request.py:1-40]() |
| **SaveRestoreConnector** | Utility class for packing and extracting `.nemo` model tarballs. | [nemo/core/connectors/save_restore_connector.py:44-82]() |
| **ModelPT** | Base PyTorch Lightning model class integrating Hydra configuration and NeMo hooks. | [nemo/core/classes/modelPT.py:60-140]() |
| **EasyMagpieTTSModel** | Decoder-only TTS model supporting multi-mode training and fast streaming inference. | [nemo/collections/tts/models/easy_magpietts.py:109-137]() |
| **CacheAwareRNNTPipeline** | Streaming inference pipeline handling feature caching and chunked RNN-T evaluation. | [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py:64-95]() |

Sources: [nemo/core/classes/modelPT.py:60-140](), [nemo/core/connectors/save_restore_connector.py:44-82](), [nemo/collections/tts/models/easy_magpietts.py:109-137](), [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py:64-95]()