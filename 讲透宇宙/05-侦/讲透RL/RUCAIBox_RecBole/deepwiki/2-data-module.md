<!-- source: DeepWiki mcp.deepwiki.com · repo RUCAIBox/RecBole · page 2 Data Module · fetched 2026-11-13 -->

# Data Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recbole/config/configurator.py](recbole/config/configurator.py)
- [recbole/data/dataloader/abstract_dataloader.py](recbole/data/dataloader/abstract_dataloader.py)
- [recbole/data/dataloader/general_dataloader.py](recbole/data/dataloader/general_dataloader.py)
- [recbole/data/dataloader/knowledge_dataloader.py](recbole/data/dataloader/knowledge_dataloader.py)
- [recbole/data/dataloader/user_dataloader.py](recbole/data/dataloader/user_dataloader.py)
- [recbole/data/dataset/dataset.py](recbole/data/dataset/dataset.py)
- [recbole/data/dataset/kg_dataset.py](recbole/data/dataset/kg_dataset.py)
- [recbole/data/dataset/sequential_dataset.py](recbole/data/dataset/sequential_dataset.py)
- [recbole/data/interaction.py](recbole/data/interaction.py)
- [recbole/data/utils.py](recbole/data/utils.py)
- [recbole/properties/overall.yaml](recbole/properties/overall.yaml)
- [recbole/sampler/sampler.py](recbole/sampler/sampler.py)
- [recbole/trainer/trainer.py](recbole/trainer/trainer.py)
- [run_test.sh](run_test.sh)
- [tests/config/test_command_line.py](tests/config/test_command_line.py)
- [tests/config/test_config.py](tests/config/test_config.py)
- [tests/config/test_config_example.yaml](tests/config/test_config_example.yaml)
- [tests/config/test_overall.py](tests/config/test_overall.py)
- [tests/data/test_dataloader.py](tests/data/test_dataloader.py)
- [tests/data/test_dataset.py](tests/data/test_dataset.py)
- [tests/data/ui_feat_preparation_and_fill_nan/ui_feat_preparation_and_fill_nan.user](tests/data/ui_feat_preparation_and_fill_nan/ui_feat_preparation_and_fill_nan.user)
- [tests/evaluation_setting/test_evaluation_setting.py](tests/evaluation_setting/test_evaluation_setting.py)
- [tests/hyper_tuning/test_hyper_tuning.py](tests/hyper_tuning/test_hyper_tuning.py)
- [tests/hyper_tuning/test_hyper_tuning_config.yaml](tests/hyper_tuning/test_hyper_tuning_config.yaml)
- [tests/hyper_tuning/test_hyper_tuning_params.yaml](tests/hyper_tuning/test_hyper_tuning_params.yaml)
- [tests/metrics/test_rank_metrics.py](tests/metrics/test_rank_metrics.py)

</details>



The Data Module is a core component in RecBole that handles all aspects of data loading, processing, and preparation for recommendation systems. This module provides flexible and efficient mechanisms to handle various data formats, perform data preprocessing, and create appropriate data structures for model training and evaluation.

For information about how models use this data, see [Model Module](#3).

## Overview of Data Flow

The Data Module orchestrates several critical steps that transform raw data into model-ready batches.

```mermaid
flowchart TD
    subgraph "Data Loading & Processing"
    A["Raw Data Files"] --> B["Configuration"]
    B --> C["Dataset Creation"]
    C --> D["Data Loading"]
    D --> E["Data Preprocessing"]
    E --> F["Filtering"]
    F --> G["Dataset Splitting"]
    end
    
    subgraph "DataLoader Preparation"
    G --> H1["Train Dataset"]
    G --> H2["Validation Dataset"]
    G --> H3["Test Dataset"]
    
    H1 --> I1["Train Dataloader"]
    H2 --> I2["Validation Dataloader"]
    H3 --> I3["Test Dataloader"]
    end
    
    subgraph "Data Feeding"
    I1 --> J["Negative Sampling"]
    I1 --> K["Batching"]
    
    I2 --> L["Evaluation Mode\n(Full-Sort/Negative Sampling)"]
    I3 --> M["Evaluation Mode\n(Full-Sort/Negative Sampling)"]
    end
```

Sources: [recbole/data/utils.py:144-217](), [recbole/data/dataset/dataset.py:147-171](), [recbole/data/dataloader/general_dataloader.py:26-71]()

## Dataset Creation Process

Dataset creation is the entry point to the Data Module. The `create_dataset` function starts the process, followed by several data processing steps:

```mermaid
flowchart LR
    A["Config Object"] --> B["create_dataset()"]
    B --> C["Dataset Class Selection"]
    C --> |"General Models"| D1["Dataset"]
    C --> |"Sequential Models"| D2["SequentialDataset"]
    C --> |"Knowledge-based Models"| D3["KnowledgeBasedDataset"]
    C --> |"Context-aware Models"| D4["Dataset"]
    
    subgraph "Dataset Processing"
    D1 --> E["_load_data()"]
    D2 --> E
    D3 --> E
    D4 --> E
    E --> F["_data_filtering()"]
    F --> G["_remap_ID_all()"]
    G --> H["_fill_nan()"]
    H --> I["_normalize()"]
    end
```

Sources: [recbole/data/utils.py:28-75](), [recbole/data/dataset/dataset.py:151-170]()

## Core Dataset Classes

RecBole uses specialized dataset classes for different recommendation tasks:

```mermaid
classDiagram
    class Dataset {
        +__init__(config)
        +_from_scratch()
        +_get_preset()
        +_get_field_from_config()
        +_load_data(token, dataset_path)
        +_data_filtering()
        +_data_processing()
        +build()
    }
    Dataset <|-- SequentialDataset
    Dataset <|-- KnowledgeBasedDataset
    
    class SequentialDataset {
        +data_augmentation()
        +_benchmark_presets()
        +build()
    }
    
    class KnowledgeBasedDataset {
        +_load_kg(token, dataset_path)
        +_load_link(token, dataset_path)
        +_filter_kg_by_triple_num()
    }
```

The `Dataset` class handles general recommendation scenarios, while `SequentialDataset` adds support for sequence modeling and `KnowledgeBasedDataset` integrates knowledge graph information.

Sources: [recbole/data/dataset/dataset.py:44-166](), [recbole/data/dataset/sequential_dataset.py:23-45](), [recbole/data/dataset/kg_dataset.py:28-60]()

## Data Preparation and DataLoader Creation

After dataset creation, the `data_preparation` function orchestrates the creation of training, validation, and test dataloaders:

```mermaid
flowchart TD
    A["Config"] --> B["Dataset"]
    B --> C["dataset.build()"]
    C --> D1["train_dataset"]
    C --> D2["valid_dataset"]
    C --> D3["test_dataset"]
    
    A --> E["create_samplers()"]
    D1 --> E
    D2 --> E
    D3 --> E
    E --> F1["train_sampler"]
    E --> F2["valid_sampler"]
    E --> F3["test_sampler"]
    
    A --> G["get_dataloader()"]
    D1 --> G
    F1 --> G
    G --> H1["TrainDataLoader"]
    
    A --> I["get_dataloader()"]
    D2 --> I
    F2 --> I
    I --> H2["Evaluation DataLoader"]
    
    A --> J["get_dataloader()"]
    D3 --> J
    F3 --> J
    J --> H3["Evaluation DataLoader"]
```

Sources: [recbole/data/utils.py:144-217](), [recbole/data/utils.py:220-299]()

## DataLoader Hierarchy

RecBole implements different dataloader classes for different training and evaluation scenarios:

```mermaid
classDiagram
    class AbstractDataLoader {
        +__init__(config, dataset, sampler, shuffle)
        +_init_batch_size_and_step()
        +collate_fn()
        +__iter__()
    }
    
    AbstractDataLoader <|-- NegSampleDataLoader
    AbstractDataLoader <|-- FullSortEvalDataLoader
    AbstractDataLoader <|-- UserDataLoader
    
    class NegSampleDataLoader {
        +_set_neg_sample_args()
        +_neg_sampling()
    }
    
    NegSampleDataLoader <|-- TrainDataLoader
    NegSampleDataLoader <|-- NegSampleEvalDataLoader
    
    class TrainDataLoader {
        +collate_fn()
    }
    
    class NegSampleEvalDataLoader {
        +collate_fn()
    }
    
    class FullSortEvalDataLoader {
        +collate_fn()
    }
    
    class UserDataLoader {
        +collate_fn()
    }
```

Each dataloader type serves a specific purpose:
- `TrainDataLoader`: Used during training, generates negative samples
- `NegSampleEvalDataLoader`: Used for evaluation with negative sampling
- `FullSortEvalDataLoader`: Used for full-sort evaluation (ranks all items for each user)
- `UserDataLoader`: Special dataloader for user-based models (like autoencoders)

Sources: [recbole/data/dataloader/abstract_dataloader.py:28-114](), [recbole/data/dataloader/general_dataloader.py:26-189](), [recbole/data/dataloader/user_dataloader.py:21-53]()

## Interaction Class

The `Interaction` class is a fundamental data structure in RecBole that stores batch data as a dictionary of tensors.

```mermaid
classDiagram
    class Interaction {
        +interaction: dict
        +__init__(interaction)
        +__iter__()
        +__getattr__(item)
        +__getitem__(index)
        +__setitem__(key, value)
        +to(device, selected_field)
        +cpu()
        +numpy()
        +repeat(sizes)
        +repeat_interleave(sizes)
        +update(interaction)
        +add_prefix(prefix)
    }
```

This class provides convenient methods for manipulating batch data, including transferring data between devices, updating with new data, and applying transformations.

Sources: [recbole/data/interaction.py:43-268]()

## Negative Sampling

Negative sampling is a crucial part of training recommendation models. RecBole provides several sampler classes for this purpose:

```mermaid
classDiagram
    class AbstractSampler {
        +set_distribution(distribution)
        +_uni_sampling(sample_num)
        +_pop_sampling(sample_num)
        +sampling(sample_num)
        +get_used_ids()
        +sample_by_key_ids(key_ids, num)
    }
    
    AbstractSampler <|-- Sampler
    AbstractSampler <|-- KGSampler
    AbstractSampler <|-- RepeatableSampler
    
    class Sampler {
        +set_phase(phase)
        +sample_by_user_ids(user_ids, item_ids, num)
    }
    
    class KGSampler {
        +sample_by_entity_ids(head_entity_ids, num)
    }
    
    class RepeatableSampler {
        +sample_by_user_ids(user_ids, item_ids, num)
    }
```

- `Sampler`: Used for general recommendation tasks
- `KGSampler`: Used for knowledge-based recommendation tasks
- `RepeatableSampler`: Ensures consistent negative samples across epochs

Sources: [recbole/sampler/sampler.py:24-369]()

## Data Filtering and Preprocessing

The `Dataset` class includes several data filtering and preprocessing methods:

### Filtering Methods
- `_filter_nan_user_or_item`: Removes NaN user or item IDs
- `_remove_duplication`: Removes duplicate user-item interactions
- `_filter_by_field_value`: Filters by specific field values
- `_filter_inter_by_user_or_item`: Filters interactions based on user/item info
- `_filter_by_inter_num`: K-core filtering (removes users/items with too few interactions)

### Preprocessing Methods
- `_fill_nan`: Handles missing values
- `_normalize`: Normalizes numerical features
- `_discretization`: Converts continuous values to discrete buckets
- `_set_label_by_threshold`: Binarizes ratings based on threshold

Sources: [recbole/data/dataset/dataset.py:172-233](), [recbole/data/dataset/dataset.py:632-675]()

## Configuration Parameters

The Data Module's behavior is controlled through various configuration parameters:

| Category | Parameters | Description |
|----------|------------|-------------|
| Dataset Basics | `dataset`, `data_path` | Dataset name and path |
| File Format | `field_separator`, `seq_separator` | Delimiters in data files |
| Key Fields | `USER_ID_FIELD`, `ITEM_ID_FIELD`, `TIME_FIELD` | Identifies key columns |
| Data Filtering | `user_inter_num_interval`, `item_inter_num_interval` | K-core filtering thresholds |
| Negative Sampling | `train_neg_sample_args` | Negative sampling configuration |
| Evaluation | `eval_args` | Evaluation settings (split, mode) |
| Batch Size | `train_batch_size`, `eval_batch_size` | Batch sizes for training/evaluation |

Example configuration for negative sampling:
```yaml
train_neg_sample_args:
  distribution: uniform  # Sampling distribution (uniform/popularity)
  sample_num: 1          # Number of negative samples per positive
  alpha: 1.0             # Power for popularity distribution
  dynamic: False         # Whether to use dynamic negative sampling
```

Sources: [recbole/properties/overall.yaml:1-52](), [recbole/config/configurator.py:417-542]()

## Using the Data Module

A typical workflow for using the Data Module involves:

```python
from recbole.config import Config
from recbole.data import create_dataset, data_preparation

# Create config with desired parameters
config = Config(model='BPR', dataset='ml-100k')

# Create and process dataset
dataset = create_dataset(config)

# Prepare data for training/evaluation
train_data, valid_data, test_data = data_preparation(config, dataset)

# Use the dataloaders
for batch_data in train_data:
    # Training process
    # ...
```

Sources: [recbole/data/utils.py:28-75](), [recbole/data/utils.py:144-217]()

## Data File Format

RecBole expects data files to follow specific formats:

1. **User-Item Interactions (`dataset.inter`)**: Contains user-item interaction records
2. **User Features (`dataset.user`)**: Optional user attribute information
3. **Item Features (`dataset.item`)**: Optional item attribute information
4. **Knowledge Graph (`dataset.kg`)**: Optional knowledge graph triples (for knowledge-based models)
5. **Entity-Item Links (`dataset.link`)**: Optional links between KG entities and items

Each file starts with a header line specifying field names and types (e.g., `user_id:token    item_id:token    rating:float`).

Sources: [recbole/data/dataset/dataset.py:257-365](), [recbole/data/dataset/kg_dataset.py:238-276]()

## Key Interfaces

The Data Module provides these key interfaces:

1. **Dataset Creation**: `create_dataset(config)`
2. **Data Preparation**: `data_preparation(config, dataset)`
3. **Dataset Building**: `dataset.build()`
4. **Interaction Access**: `interaction[field_name]`
5. **DataLoader Iteration**: `for batch_data in train_data: ...`

Sources: [recbole/data/utils.py:28-75](), [recbole/data/utils.py:144-217](), [recbole/data/interaction.py:133-142]()

## Common Patterns and Best Practices

1. **Saving and Loading Datasets**: Use `config['save_dataset'] = True` to save processed datasets for faster loading in subsequent runs.
2. **Customizing Data Filtering**: Adjust filtering parameters like `user_inter_num_interval` to control data density.
3. **Configuring Negative Sampling**: Use `train_neg_sample_args` to customize negative sampling behavior.
4. **Choosing Evaluation Modes**: Set `eval_args.mode` to `full` for full-sort evaluation or `uni100` for evaluation with 100 sampled negatives.

Sources: [recbole/data/utils.py:59-70](), [recbole/config/configurator.py:417-567]()

The Data Module is a flexible system designed to handle diverse recommendation scenarios, support different data formats, and efficiently process data for various recommendation tasks.

---

