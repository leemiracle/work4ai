<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl · page 9 Data Pipeline · fetched 2026-11-13 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/utils/dataset/test_rl_dataset_on_cpu.py](tests/utils/dataset/test_rl_dataset_on_cpu.py)
- [verl/trainer/config/data/legacy_data.yaml](verl/trainer/config/data/legacy_data.yaml)
- [verl/utils/dataset/rl_dataset.py](verl/utils/dataset/rl_dataset.py)
- [verl/utils/dataset/vision_utils.py](verl/utils/dataset/vision_utils.py)

</details>



The data pipeline system handles loading, preprocessing, and batching training data for RLHF and SFT training workflows. It supports multiple file formats (Parquet, JSON), multi-modal inputs (images, videos), multi-turn conversations, and dynamic data generation.

For information about how data flows through the training loop after batching, see [Training Loop](#5.2). For configuration of data parameters, see [Configuration System](#10).

---

## Architecture Overview

The data pipeline consists of three main stages: **file loading**, **preprocessing**, and **batching**. The system supports standard RLHF prompt-response data as well as complex multi-turn SFT data.

Title: DataPipelineArchitecture
```mermaid
graph TB
    subgraph DataSources["Data Sources"]
        ParquetFiles["Parquet Files"]
        JSONFiles["JSON Files"]
        Download["copy_to_local()"]
    end

    subgraph LoadingStage["Loading Stage"]
        HFDataset["datasets.load_dataset()"]
        PandasDF["pd.read_parquet()"]
    end

    subgraph DatasetClasses["Dataset Classes"]
        RLHFDataset["verl.utils.dataset.rl_dataset.RLHFDataset"]
        MultiTurnSFTDataset["verl.utils.dataset.multiturn_sft_dataset.MultiTurnSFTDataset"]
    end

    subgraph Preprocessing["Preprocessing"]
        TokenizeFilter["_read_files_and_tokenize()"]
        TurnProcess["_read_files_and_process()"]
        ProcessVision["process_image() / process_video()"]
    end

    subgraph BatchingStage["Batching Stage"]
        CollateFn["collate_fn()"]
        StatefulDataLoader["torchdata.stateful_dataloader.StatefulDataLoader"]
    end

    subgraph TrainingSpace["Training Space"]
        DataProto["verl.protocol.DataProto"]
    end

    ParquetFiles --> Download
    JSONFiles --> Download
    Download --> HFDataset
    Download --> PandasDF
    HFDataset --> RLHFDataset
    PandasDF --> MultiTurnSFTDataset
    RLHFDataset --> TokenizeFilter
    MultiTurnSFTDataset --> TurnProcess
    TokenizeFilter --> ProcessVision
    TurnProcess --> ProcessVision
    ProcessVision --> CollateFn
    CollateFn --> StatefulDataLoader
    StatefulDataLoader --> DataProto
```
Sources: [verl/utils/dataset/rl_dataset.py:72-145](), [verl/utils/dataset/rl_dataset.py:41-69](), [verl/utils/dataset/rl_dataset.py:162-173]()

---

## Core Dataset Implementations

### RLHFDataset
The `RLHFDataset` class is the primary implementation for RL workflows, defined in `verl.utils.dataset.rl_dataset` [verl/utils/dataset/rl_dataset.py:72-72](). It reads Parquet/JSON files into a HuggingFace `Dataset` and tokenizes prompts for rollout generation [verl/utils/dataset/rl_dataset.py:169-173](). It includes logic for caching remote files locally via `copy_to_local` [verl/utils/dataset/rl_dataset.py:163-167]() and filtering prompts that exceed the `max_prompt_length` [verl/utils/dataset/rl_dataset.py:115-119](). It also supports multimodal preprocessors via `ProcessorMixin` [verl/utils/dataset/rl_dataset.py:94-94]() and handles tool-use schemas for length filtering by mirroring `AgentLoopWorker` tool loading [verl/utils/dataset/rl_dataset.py:123-145]().
Sources: [verl/utils/dataset/rl_dataset.py:72-145](), [verl/utils/dataset/rl_dataset.py:162-173]()

### MultiTurnSFTDataset
The `MultiTurnSFTDataset` supports conversations where each assistant response should be trained. It processes multi-turn messages, extracting `input_ids`, `loss_mask`, and `position_ids` for each turn, managing padding modes and sequence alignment.
Sources: [verl/utils/dataset/rl_dataset.py:72-145]()

### Stateful Loading and Batching
For fault-tolerant training, `verl` utilizes `StatefulDataLoader`. The `collate_fn` handles both tensor data by stacking them and non-tensor data by converting them to object-type `np.ndarray` [verl/utils/dataset/rl_dataset.py:41-69]().
Sources: [verl/utils/dataset/rl_dataset.py:41-69]()

---

## Child Pages Detail

### Dataset Format and Preparation
Explains the expected schema for RLHF and SFT data. It details requirements for Parquet/JSON formats, schema requirements like `prompt_key` [verl/trainer/config/data/legacy_data.yaml:27-27](), and data preprocessing scripts. It also covers the application of chat templates and multimodal processor inputs [verl/utils/dataset/rl_dataset.py:120-121]().
For details, see [Dataset Format and Preparation](#9.1).

### Data Loading and Batching
Covers the integration with `StatefulDataLoader` for fault-tolerant training and the specialized `collate_fn` which manages the creation of `DataProto` objects. It also details prompt filtering [verl/utils/dataset/rl_dataset.py:119-119]() and multi-modal handling [verl/utils/dataset/vision_utils.py:22-131]().
For details, see [Data Loading and Batching](#9.2).

### Dynamic Dataset Generation
Documents the `TransferQueue`-based dynamic data generation system that enables streaming data between rollout and training workers, including curriculum sampling and proposer models.
For details, see [Dynamic Dataset Generation](#9.3).

Sources: [verl/utils/dataset/rl_dataset.py:72-145]()

---

## Multi-Modal Data Processing

The pipeline provides utilities for Vision-Language Models (VLMs), converting image/video inputs into tensors compatible with model backends.

| Function | File | Purpose |
|----------|------|---------|
| `process_image()` | [verl/utils/dataset/vision_utils.py:22-36]() | Converts PIL images or bytes to RGB format for model input. |
| `process_video()` | [verl/utils/dataset/vision_utils.py:67-106]() | Samples frames from video files based on `fps` or `nframes` rules. |
| `process_multi_modal_inputs_for_minicpmo()` | [verl/utils/dataset/vision_utils.py:109-131]() | Adjusts image bounds for MiniCPM-o alignment using cumulative sequence lengths. |

Sources: [verl/utils/dataset/vision_utils.py:22-131]()

---

## Integration with Training Pipeline

Data is typically converted into `DataProto` objects before being passed to workers. The `RLHFDataset` and associated samplers work in conjunction to provide batches to training orchestrators.

Title: DataEntityToCodeMapping
```mermaid
graph LR
    Config["DictConfig legacy_data.yaml"]
    DatasetObject["RLHFDataset rl_dataset.py"]
    Collate["collate_fn rl_dataset.py"]
    Loader["StatefulDataLoader torchdata"]
    Proto["DataProto protocol.py"]

    Config --> DatasetObject
    DatasetObject --> Collate
    Collate --> Loader
    Loader --> Proto
```

Sources: [verl/utils/dataset/rl_dataset.py:72-145](), [verl/utils/dataset/rl_dataset.py:41-69](), [verl/trainer/config/data/legacy_data.yaml:1-127]()

---

