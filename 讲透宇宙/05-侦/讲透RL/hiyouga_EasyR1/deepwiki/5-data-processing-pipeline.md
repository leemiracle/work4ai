<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/EasyR1 · page 5 Data Processing Pipeline · fetched 2026-11-13 -->

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_dataset.py](tests/test_dataset.py)
- [verl/trainer/config.py](verl/trainer/config.py)
- [verl/trainer/data_loader.py](verl/trainer/data_loader.py)
- [verl/utils/dataset.py](verl/utils/dataset.py)
- [verl/workers/rollout/vllm_rollout_spmd.py](verl/workers/rollout/vllm_rollout_spmd.py)

</details>



This page provides an overview of how data flows through EasyR1, from raw datasets to model-ready inputs. The data processing pipeline handles text-only and multimodal data (images/videos), applies prompt formatting, manages sequence lengths, and packages data into the `DataProto` protocol for distributed processing.

The pipeline consists of three main stages:

1. **Dataset Loading and Preprocessing** ([Page 5.1](5.1)) - Raw data is loaded via `RLHFDataset` and filtered
2. **DataProto Protocol** ([Page 5.2](5.2)) - Data is packaged into `DataProto` objects for component communication
3. **Multi-Modal Processing** ([Page 5.3](5.3)) - Images and videos are processed with special position ID handling

## High-Level Pipeline Architecture

The complete data flow from raw files to model inputs involves these key components:
</thinking>

**Data Processing Pipeline Flow**
```mermaid
flowchart TB
    subgraph "Stage 1: Dataset Loading"
        RawFiles["Raw Data Files<br/>(JSON/Parquet/HF)"]
        RLHFDataset["RLHFDataset<br/>verl/utils/dataset.py"]
        Filter["_filter_overlong_prompts"]
    end
    
    subgraph "Stage 2: DataLoader Creation"
        CreateDataloader["create_dataloader()<br/>verl/trainer/data_loader.py"]
        StatefulDataLoader["StatefulDataLoader<br/>(torchdata)"]
        CollateFn["collate_fn()<br/>verl/utils/dataset.py"]
    end
    
    subgraph "Stage 3: DataProto Packaging"
        Batch["TensorDict batch"]
        NonTensorBatch["non_tensor_batch<br/>(numpy arrays)"]
        MetaInfo["meta_info dict"]
        DataProto["DataProto<br/>verl/protocol.py"]
    end
    
    subgraph "Stage 4: Distribution"
        RayTrainer["RayPPOTrainer"]
        Workers["FSDPWorker/<br/>vLLMRollout"]
    end
    
    RawFiles --> RLHFDataset
    RLHFDataset --> Filter
    Filter --> CreateDataloader
    CreateDataloader --> StatefulDataLoader
    StatefulDataLoader --> CollateFn
    
    CollateFn --> Batch
    CollateFn --> NonTensorBatch
    Batch --> DataProto
    NonTensorBatch --> DataProto
    MetaInfo --> DataProto
    
    DataProto --> RayTrainer
    RayTrainer --> Workers
```

Sources: [verl/utils/dataset.py:92-315](), [verl/trainer/data_loader.py:26-106](), [verl/protocol.py]()

## Overview

EasyR1's data processing system is built around several key abstractions:

- **`RLHFDataset`**: PyTorch `Dataset` subclass that loads and preprocesses data
- **`StatefulDataLoader`**: Resumable data iterator for distributed training
- **`collate_fn`**: Batch collation function handling mixed tensor/non-tensor data
- **`DataProto`**: Protocol object encapsulating batches for inter-component communication
- **Multi-modal processors**: Image/video processing with specialized position ID generation

**Key Components and Code Entities**
```mermaid
graph TB
    subgraph "Configuration Layer"
        DataConfig["DataConfig<br/>verl/trainer/config.py:36-63"]
    end
    
    subgraph "Dataset Layer"
        RLHFDataset["RLHFDataset<br/>verl/utils/dataset.py:92-315"]
        ProcessImage["process_image()<br/>verl/utils/dataset.py:53-78"]
        ProcessVideo["process_video()<br/>verl/utils/dataset.py:80-90"]
        BuildMessages["_build_messages()<br/>line 157-186"]
        FilterOverlong["_filter_overlong_prompts()<br/>line 187-218"]
    end
    
    subgraph "DataLoader Layer"
        CreateDataloader["create_dataloader()<br/>verl/trainer/data_loader.py:26"]
        StatefulDataLoader["StatefulDataLoader<br/>torchdata library"]
        CollateFn["collate_fn()<br/>verl/utils/dataset.py:34-51"]
    end
    
    subgraph "Protocol Layer"
        DataProto["DataProto<br/>verl/protocol.py"]
        TensorDict["TensorDict batch"]
        NonTensorBatch["non_tensor_batch"]
        MetaInfo["meta_info"]
    end
    
    DataConfig --> CreateDataloader
    CreateDataloader --> RLHFDataset
    RLHFDataset --> ProcessImage
    RLHFDataset --> ProcessVideo
    RLHFDataset --> BuildMessages
    RLHFDataset --> FilterOverlong
    RLHFDataset --> CollateFn
    CollateFn --> StatefulDataLoader
    StatefulDataLoader --> DataProto
    TensorDict --> DataProto
    NonTensorBatch --> DataProto
    MetaInfo --> DataProto
```

Sources: [verl/trainer/config.py:36-63](), [verl/utils/dataset.py:34-315](), [verl/trainer/data_loader.py:26-106]()

## Dataset and DataLoader

The `RLHFDataset` class ([Page 5.1](5.1)) loads data from multiple sources and applies preprocessing:

- **Data sources**: Local JSON/Parquet files, directories, or Hugging Face Hub datasets
- **Preprocessing**: Jinja2 template application, tokenization, position ID generation
- **Filtering**: Optional removal of prompts exceeding `max_prompt_length`
- **Multi-modal support**: Integrated image/video processing with specialized position IDs

The `create_dataloader` function creates `StatefulDataLoader` instances for training and validation:

| Configuration | Training | Validation |
|---------------|----------|------------|
| Batch Size | `mini_rollout_batch_size` or `rollout_batch_size` | `val_batch_size` or full dataset |
| Sampling | `RandomSampler` (seeded) or `SequentialSampler` | `SequentialSampler` |
| Workers | 8 | 8 |
| Drop Last | True | False |

The `collate_fn` function handles batching by separating tensor data (stacked via `torch.stack`) from non-tensor data (converted to `numpy.ndarray` with `dtype=object`).

Sources: [verl/utils/dataset.py:92-315](), [verl/trainer/data_loader.py:26-106]()

## DataProto Protocol

The `DataProto` class ([Page 5.2](5.2)) is the primary data structure for communication between components (RayPPOTrainer, FSDPWorker, vLLMRollout). It encapsulates three types of data:

**DataProto Structure**
```mermaid
classDiagram
    class DataProto {
        +batch: TensorDict
        +non_tensor_batch: dict
        +meta_info: dict
    }
    
    class TensorDict {
        +input_ids: Tensor
        +attention_mask: Tensor
        +position_ids: Tensor
        +response_mask: Tensor
        +rewards: Tensor
        +values: Tensor
    }
    
    class NonTensorBatch {
        +raw_prompt_ids: ndarray
        +multi_modal_data: ndarray
        +ground_truth: ndarray
    }
    
    class MetaInfo {
        +eos_token_id: int
        +min_pixels: int
        +max_pixels: int
        +video_fps: float
        +temperature: float
        +top_p: float
    }
    
    DataProto --> TensorDict
    DataProto --> NonTensorBatch
    DataProto --> MetaInfo
```

### DataProto Fields

| Field | Type | Content | Purpose |
|-------|------|---------|---------|
| `batch` | `TensorDict` | Tensors (input_ids, attention_mask, position_ids, etc.) | Model inputs and training targets |
| `non_tensor_batch` | `dict[str, ndarray]` | Non-tensor data (images, prompts, ground truth) | Auxiliary data not processable as tensors |
| `meta_info` | `dict` | Configuration metadata (eos_token_id, sampling params) | Runtime parameters for processing |

### DataProto Usage in Pipeline

The `collate_fn` produces a dictionary that is later wrapped in `DataProto`:

**Collation and DataProto Creation**
```mermaid
flowchart LR
    subgraph "collate_fn"
        Features["Dataset Items<br/>(list of dicts)"]
        SeparateTensors["Separate by type"]
        StackTensors["torch.stack tensors"]
        ArrayNonTensors["numpy.array non-tensors"]
        BatchDict["Batched dict"]
    end
    
    subgraph "DataProto Packaging"
        ExtractTensors["Extract tensor keys"]
        ExtractNonTensors["Extract non-tensor keys"]
        AddMetaInfo["Add meta_info"]
        CreateDataProto["DataProto(batch, non_tensor_batch, meta_info)"]
    end
    
    Features --> SeparateTensors
    SeparateTensors --> StackTensors
    SeparateTensors --> ArrayNonTensors
    StackTensors --> BatchDict
    ArrayNonTensors --> BatchDict
    BatchDict --> ExtractTensors
    BatchDict --> ExtractNonTensors
    ExtractTensors --> CreateDataProto
    ExtractNonTensors --> CreateDataProto
    AddMetaInfo --> CreateDataProto
```

Example `DataProto` content after collation:
```python
DataProto(
    batch=TensorDict({
        'input_ids': torch.tensor([[...]]),         # (batch_size, seq_len)
        'attention_mask': torch.tensor([[...]]),    # (batch_size, seq_len)
        'position_ids': torch.tensor([[...]]),      # (batch_size, 4, seq_len) for VLMs
    }, batch_size=batch_size),
    non_tensor_batch={
        'raw_prompt_ids': np.array([...], dtype=object),
        'multi_modal_data': np.array([{'images': [...]}], dtype=object),
        'ground_truth': np.array(['answer1', 'answer2'], dtype=object),
    },
    meta_info={
        'eos_token_id': 151645,
        'min_pixels': 262144,
        'max_pixels': 4194304,
        'video_fps': 2.0,
    }
)
```

Sources: [verl/protocol.py](), [verl/utils/dataset.py:34-51](), [verl/workers/rollout/vllm_rollout_spmd.py:181-278]()

### Complete Data Processing Pipeline

**End-to-End Data Flow**
```mermaid
flowchart TD
    subgraph "Data Sources"
        DataPath["data_path specification"]
        Templates["Jinja2 template files"]
        MediaFiles["Image/Video files"]
    end
    
    subgraph "Dataset Creation"
        LoadDataset["load_dataset()"]
        InitRLHFDataset["RLHFDataset.__init__()"]
        FilterLong["_filter_overlong_prompts()"]
    end
    
    subgraph "Per-Item Processing"
        GetItem["__getitem__(index)"]
        BuildMessages["_build_messages()"]
        ProcessMedia["process_image/process_video"]
        ApplyProcessor["processor() or tokenizer()"]
        PostProcessData["VF.postprocess_data()"]
    end
    
    subgraph "Batch Processing"
        CollateFunction["collate_fn()"]
        StatefulLoader["StatefulDataLoader"]
        BatchOutput["Training/Validation Batches"]
    end
    
    DataPath --> LoadDataset
    Templates --> InitRLHFDataset
    MediaFiles --> InitRLHFDataset
    LoadDataset --> InitRLHFDataset
    InitRLHFDataset --> FilterLong
    FilterLong --> GetItem
    
    GetItem --> BuildMessages
    BuildMessages --> ProcessMedia
    ProcessMedia --> ApplyProcessor
    ApplyProcessor --> PostProcessData
    PostProcessData --> CollateFunction
    
    CollateFunction --> StatefulLoader
    StatefulLoader --> BatchOutput
```

Sources: [verl/utils/dataset.py:88-302](), [verl/trainer/data_loader.py:26-103]()

## Data Collation

For batched processing, EasyR1 provides a custom `collate_fn` function that properly handles both tensor and non-tensor data types:

1. Tensor data is stacked along the batch dimension
2. Non-tensor data (like original prompts or images) is converted to NumPy object arrays
3. This ensures all data types maintain their original structure in batched form

This approach allows for efficient batch processing while preserving any data structures that cannot be converted to tensors.

Sources: [verl/utils/dataset.py:34-50]()

---

