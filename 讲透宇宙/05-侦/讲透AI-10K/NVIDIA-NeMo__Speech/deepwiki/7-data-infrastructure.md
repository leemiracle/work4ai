<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Speech · page 7 Data Infrastructure · fetched 2026-11-19 -->

# Data Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/train-speech-llm/SKILL.md](.claude/skills/train-speech-llm/SKILL.md)
- [docs/source/dataloaders.rst](docs/source/dataloaders.rst)
- [docs/source/speechlm2/configs.rst](docs/source/speechlm2/configs.rst)
- [examples/speechlm2/conf/salm_automodel.yaml](examples/speechlm2/conf/salm_automodel.yaml)
- [examples/speechlm2/conf/salm_automodel_pee.yaml](examples/speechlm2/conf/salm_automodel_pee.yaml)
- [examples/speechlm2/conf/salm_nemotron.yaml](examples/speechlm2/conf/salm_nemotron.yaml)
- [nemo/collections/common/data/lhotse/broadcasting.py](nemo/collections/common/data/lhotse/broadcasting.py)
- [nemo/collections/common/data/lhotse/dataloader.py](nemo/collections/common/data/lhotse/dataloader.py)
- [tests/collections/common/data/lhotse/test_broadcasting.py](tests/collections/common/data/lhotse/test_broadcasting.py)
- [tests/collections/common/test_lhotse_packed_sequence_sampler.py](tests/collections/common/test_lhotse_packed_sequence_sampler.py)
- [tests/collections/speechlm2/test_example_configs.py](tests/collections/speechlm2/test_example_configs.py)

</details>



The NeMo Speech Data Infrastructure provides a unified, scalable, and modular framework for handling diverse data types across ASR, TTS, Audio, and SpeechLM2 collections. It leverages **Lhotse** for flexible data manipulation, supports multiple manifest formats (JSONL, Parquet, Tarred), and includes a robust tokenization system for multilingual and multimodal tasks alongside CP/TP-aware distributed broadcasting [nemo/collections/common/data/lhotse/broadcasting.py:15-48]().

### Infrastructure Overview

The data pipeline is designed to handle everything from small local datasets to massive, multi-terabyte web-scale data. It bridges the gap between raw audio/text files and the semantic objects used during training, while ensuring synchronization across tensor-parallel (TP) and context-parallel (CP) sub-meshes via `BroadcastingDataLoader` [nemo/collections/common/data/lhotse/broadcasting.py:111-131]().

Title: "Data Infrastructure Processing Pipeline"
```mermaid
graph TD
    subgraph "Data Sources [Manifests & Tars]"
        A["NeMo JSONL (.json)"] --> D["read_cutset_from_config"]
        B["Lhotse Shar (.tar)"] --> D
        C["Parquet (.parquet)"] --> D
        MC["Multimodal (.jsonl)"] --> D
    end

    subgraph "Processing Engine [nemo/collections/common/data/lhotse/]"
        D --> E["DynamicBucketingSampler"]
        E --> F["LhotseSpeechToTextBpeDataset"]
        F --> AGG["TokenizerWrapper"]
    end

    subgraph "Distributed Training"
        AGG --> G["BroadcastingDataLoader"]
        G --> H["ModelPT.training_step()"]
    end

    style D stroke-width:2px
    style G stroke-width:2px
```
Sources: [nemo/collections/common/data/lhotse/dataloader.py:31-63](), [nemo/collections/common/data/lhotse/cutset.py:128-150](), [nemo/collections/asr/data/audio_to_text_lhotse.py:28-51](), [nemo/collections/common/data/lhotse/broadcasting.py:111-131]()

---

### [Lhotse Data Loading](#7.1)

NeMo integrates **Lhotse** to manage "Cuts"—abstractions that combine audio metadata, transcriptions, and custom fields [docs/source/dataloaders.rst:7-19](). This integration allows for advanced features like dynamic bucketing, packed sequence sampling, and on-the-fly mixing.

*   **Dataloader Configuration & Creation**: Structured configuration is managed via `LhotseDataLoadingConfig` [nemo/collections/common/data/lhotse/dataloader.py:82-150](), while `get_lhotse_dataloader_from_config` initializes samplers.
*   **Data Parsers**: Supports various formats via the `data_type_parser` registry, including `nemo`, `nemo_tarred`, `lhotse_shar`, `parquet`, and `multimodal_conversation` [docs/source/dataloaders.rst:109-160]().
*   **Distributed Broadcasting**: `BroadcastingDataLoader` and `is_dp_source_rank()` guarantee that ranks within a ``(cp, tp)`` sub-mesh process identical global batches [nemo/collections/common/data/lhotse/broadcasting.py:31-81]().

For details, see [Lhotse Data Loading](#7.1).

Sources: [docs/source/dataloaders.rst:7-19](), [nemo/collections/common/data/lhotse/dataloader.py:82-150](), [nemo/collections/common/data/lhotse/broadcasting.py:31-131]()

---

### [Tokenizers](#7.2)

Tokenization in NeMo Speech converts text into discrete IDs. The infrastructure supports a wide array of tokenization schemes tailored for different languages and tasks.

*   **ASR & NLP**: Integration with `SentencePieceTokenizer` and HuggingFace `AutoTokenizer` [nemo/collections/common/tokenizers/huggingface/auto_tokenizer.py:28-52]().
*   **Multimodal**: The `CanaryTokenizer` (using `TokenizerWrapper`) handles multi-task prompts and language-specific tokens [nemo/collections/common/data/lhotse/dataloader.py:74-74]().
*   **TTS Specific**: Specialized tokenizers for phonemes (IPA, ARPABET) and character-level processing.

For details, see [Tokenizers](#7.2).

Sources: [nemo/collections/common/tokenizers/sentencepiece_tokenizer.py:124-146](), [nemo/collections/common/tokenizers/huggingface/auto_tokenizer.py:28-52](), [nemo/collections/common/data/lhotse/text_adapters.py:61-115]()

---

### [Dataset Processing Scripts](#7.3)

NeMo provides utilities to prepare raw data for high-performance training, located primarily in the `scripts/` directory.

*   **Standard Datasets**: Scripts for corpus downloading and text normalization.
*   **Tarred Datasets**: Conversion scripts for transforming JSONL manifests into sharded tarballs [docs/source/asr/datasets.rst:116-126]().
*   **Index Packing**: `convert_indexes_to_idxpack.py` bundles multiple `.idx` sidecars into a single `.idxpack` for streamlined deployment [scripts/dataloading/convert_indexes_to_idxpack.py:32-36]().
*   **TTS & Speaker Tasks**: Specialized preprocessing pipelines for computing acoustic features, pitch alignments, and speaker diarization manifests.

For details, see [Dataset Processing Scripts](#7.3).

Sources: [docs/source/asr/datasets.rst:116-158](), [scripts/dataloading/convert_indexes_to_idxpack.py:17-36]()

---

### [Common Metrics and Losses](#7.4)

Shared utilities for evaluating model performance and calculating optimization objectives.

*   **Metrics**: Word Error Rate (WER), Character Error Rate (CER), BLEU, and MER.
*   **Multimodal Metrics**: `MultiTaskMetric` with constraint patterns for Canary-style models.
*   **Losses**: Smoothed cross-entropy / label smoothing, CTC loss, RNN-T loss, and specialized latent speaker supervision.

For details, see [Common Metrics and Losses](#7.4).

Sources: [nemo/collections/common/losses/latent_speaker_supervision_loss.py:1-40]()

---

### Code Mapping: Natural Language Space to Code Entity Space

The diagrams below map conceptual data infrastructure abstractions directly to their corresponding code entities, classes, and modules within the repository.

Title: "Natural Language to Code Entity Space - Dataloading & Sampling"
```mermaid
classDiagram
    class LhotseDataLoadingConfig {
        +input_cfg
        +batch_duration
        +use_bucketing
        +reweight_temperature
    }
    class BroadcastingDataLoader {
        -_source
        -_mesh
        +__iter__()
        +state_dict()
    }
    class PackedSequenceDynamicCutSampler {
        +constraint
        +packing_buffer_size
    }
    class TokenizerWrapper {
        +tokenizer: TokenizerSpec
        +__call__()
    }

    LhotseDataLoadingConfig --|> get_lhotse_dataloader_from_config : "Configures"
    BroadcastingDataLoader --> broadcast_batch : "Invokes on iteration"
    PackedSequenceDynamicCutSampler --> MultimodalSamplingConstraint : "Uses constraint"
    TokenizerWrapper --> SentencePieceTokenizer : "Wraps underlying tokenizers"
```
Sources: [nemo/collections/common/data/lhotse/dataloader.py:71-150](), [nemo/collections/common/data/lhotse/broadcasting.py:111-131](), [nemo/collections/common/data/lhotse/packed_sequence_sampler.py:35-57]()

Title: "Natural Language to Code Entity Space - Parsers and Adapters"
```mermaid
classDiagram
    class LazyNeMoIterator {
        +path
        +text_field
        +indexed: bool
        +__iter__()
    }
    class NeMoMultimodalConversationJsonlAdapter {
        +path
        +__iter__()
    }
    class AudioTokenEstimator {
        +from_config()
    }

    read_cutset_from_config --> LazyNeMoIterator : "Parses 'nemo'"
    read_cutset_from_config --> NeMoMultimodalConversationJsonlAdapter : "Parses 'multimodal_conversation'"
    MultimodalSamplingConstraint --> AudioTokenEstimator : "Estimates sequence lengths"
```
Sources: [nemo/collections/common/data/lhotse/cutset.py:128-184](), [nemo/collections/common/data/lhotse/audio_token_estimator.py:48-60]()

---

