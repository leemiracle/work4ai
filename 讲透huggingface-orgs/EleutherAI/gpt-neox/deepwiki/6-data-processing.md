<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/gpt-neox · page 6 Data Processing · fetched 2026-11-18 -->

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/README.md](configs/README.md)
- [megatron/checkpointing.py](megatron/checkpointing.py)
- [megatron/data/blendable_dataset.py](megatron/data/blendable_dataset.py)
- [megatron/data/data_utils.py](megatron/data/data_utils.py)
- [megatron/data/gpt2_dataset.py](megatron/data/gpt2_dataset.py)
- [megatron/data/indexed_dataset.py](megatron/data/indexed_dataset.py)
- [megatron/data/samplers.py](megatron/data/samplers.py)
- [megatron/model/word_embeddings.py](megatron/model/word_embeddings.py)
- [prepare_data.py](prepare_data.py)
- [tools/datasets/preprocess_data_with_chat_template.py](tools/datasets/preprocess_data_with_chat_template.py)

</details>



This page documents the data processing pipeline in GPT-NeoX, covering how text data is prepared, processed, and loaded for training large language models. It describes the journey from raw text files to efficiently batched training samples that feed into the model training loop.

For information about the training system itself, see [Training System](#4), and for information about tokenization specifically, see [Tokenization](#6.3).

## Overview of the Data Processing Pipeline

GPT-NeoX implements a sophisticated data processing pipeline that efficiently handles large text corpora. The pipeline consists of several stages, from raw text processing to creating memory-mapped indexed datasets and finally loading batched data during training.

```mermaid
flowchart TD
    subgraph "Raw Data Processing"
        RawText["Raw Text Files"] --> Tokenizer["Tokenization"]
        Tokenizer --> BinaryConversion["Binary Conversion"]
    end

    subgraph "Indexed Dataset Creation"
        BinaryConversion --> IndexedDataset["IndexedDataset/MMapIndexedDataset"]
        IndexedDataset --> |"stores"| DocumentIndex["Document Index"]
        IndexedDataset --> |"stores"| Sizes["Token Sizes"]
        IndexedDataset --> |"stores"| BinaryData["Binary Token Data"]
    end

    subgraph "Dataset Construction"
        IndexedDataset --> GPT2Dataset["GPT2Dataset"]
        MultipleDatasets["Multiple Datasets"] --> BlendableDataset["BlendableDataset"]
        GPT2Dataset --> |"can be combined in"| BlendableDataset
    end

    subgraph "Data Loading"
        BlendableDataset --> DataLoader["torch.utils.data.DataLoader"]
        GPT2Dataset --> DataLoader
        DataLoader --> |"uses"| DistributedBatchSampler["DistributedBatchSampler"]
        DistributedBatchSampler --> |"feeds"| TrainingLoop["Training Loop"]
    end
```

Sources: [megatron/data/indexed_dataset.py:1-596](), [megatron/data/gpt2_dataset.py:1-482](), [megatron/data/data_utils.py:1-816](), [megatron/data/blendable_dataset.py:1-82]()

## Data Preparation

Before training, raw text data must be converted into an optimized format for efficient loading. GPT-NeoX provides utilities to prepare datasets from various sources.

### Dataset Preparation Process

```mermaid
flowchart LR
    subgraph "Preprocessing Tools"
        prepareData["prepare_data.py"]
        preprocessScript["tools/datasets/preprocess_data_with_chat_template.py"]
    end

    subgraph "Preprocessing Steps"
        rawText["Raw Text"] --> Tokenization["Tokenize Text"]
        Tokenization --> BinaryConversion["Convert to Binary"]
        BinaryConversion --> IndexCreation["Create Index Files"]
    end

    prepareData --> |"calls"| Tokenization
    preprocessScript --> |"specialized for chat data"| Tokenization
    
    IndexCreation --> |"produces"| BinaryFile[".bin file\n(token data)"]
    IndexCreation --> |"produces"| IndexFile[".idx file\n(metadata)"]
```

Sources: [prepare_data.py:1-77](), [tools/datasets/preprocess_data_with_chat_template.py:1-416]()

The data preparation process converts raw text into memory-mapped indexed binary files that can be efficiently loaded during training. GPT-NeoX supports several data implementations:

- **mmap**: Memory-mapped implementation (most efficient for large datasets)
- **lazy**: Loads data lazily 
- **cached**: Caches data in memory

### Data Format Configuration

In the configuration file, you can specify the data format and paths:

```yaml
# Data settings
"data_impl": "mmap",           # Data implementation (mmap, lazy, cached)
"split": "949,50,1",           # Data split ratio (train/valid/test)
"data_path": "data/my_dataset" # Path to preprocessed dataset
```

Alternatively, for more complex setups with multiple datasets:

```yaml
"train_data_paths": ["data/dataset1", "data/dataset2"],
"valid_data_paths": ["data/valid1", "data/valid2"],
"test_data_paths": ["data/test1", "data/test2"]
```

Sources: [configs/README.md:194-199](), [configs/README.md:240-263]()

## Indexed Dataset System

GPT-NeoX uses an indexed dataset system based on memory-mapped files for efficient data access.

### Indexed Dataset Structure

```mermaid
classDiagram
    class IndexedDataset {
        +path
        +data_file
        +dim_offsets
        +data_offsets
        +sizes
        +doc_idx
        +read_index()
        +get_item(idx)
    }
    
    class MMapIndexedDataset {
        +_bin_buffer_mmap
        +_index
        +get_item(idx)
        +get(idx, offset, length)
    }
    
    class MMapIndexedDataset.Index {
        +_dtype
        +_sizes
        +_pointers
        +_doc_idx
        +get_item(i)
    }
    
    IndexedDataset <|-- MMapIndexedDataset
    MMapIndexedDataset *-- MMapIndexedDataset.Index
```

Sources: [megatron/data/indexed_dataset.py:131-170](), [megatron/data/indexed_dataset.py:340-558]()

The indexed dataset system consists of two main files:
- **.bin file**: Contains the actual token data in a binary format
- **.idx file**: Contains metadata including document indices, sizes, and offsets

This implementation allows for efficient random access to arbitrary slices of the dataset without loading the entire dataset into memory.

### Dataset Builders

To create indexed datasets, GPT-NeoX provides dataset builder classes:

```mermaid
classDiagram
    class IndexedDatasetBuilder {
        +out_file
        +dtype
        +data_offsets
        +dim_offsets
        +sizes
        +doc_idx
        +add_item(np_array)
        +end_document()
        +finalize(index_file)
    }
    
    class MMapIndexedDatasetBuilder {
        +_data_file
        +_dtype
        +_sizes
        +_doc_idx
        +add_item(np_array)
        +end_document()
        +finalize(index_file)
    }
    
    IndexedDatasetBuilder ..> IndexedDataset : builds
    MMapIndexedDatasetBuilder ..> MMapIndexedDataset : builds
```

Sources: [megatron/data/indexed_dataset.py:268-332](), [megatron/data/indexed_dataset.py:560-595]()

## GPT2Dataset

The `GPT2Dataset` class is the core dataset implementation used in GPT-NeoX. It handles the loading and processing of indexed datasets for training language models.

### GPT2Dataset Structure and Operation

```mermaid
flowchart TD
    subgraph "GPT2Dataset Components"
        IndexedData["Indexed Dataset (.bin/.idx)"] --> GPT2Dataset["GPT2Dataset"]
        DocumentIndices["Document Indices"] --> GPT2Dataset
        GPT2Dataset --> |"builds"| DocIdx["doc_idx\n(document indices)"]
        GPT2Dataset --> |"builds"| SampleIdx["sample_idx\n(sample indices/offsets)"]
        GPT2Dataset --> |"builds"| ShuffleIdx["shuffle_idx\n(randomized indices)"]
    end

    subgraph "Sample Retrieval"
        SampleRequest["__getitem__(idx)"] --> GetShuffleIdx["Get shuffled index"]
        GetShuffleIdx --> GetSampleIndices["Get sample indices"]
        GetSampleIndices --> FetchTokens["Fetch tokens from dataset"]
        FetchTokens --> CreateBatch["Create batch dictionary"]
    end
    
    GPT2Dataset --> SampleRequest
```

Sources: [megatron/data/gpt2_dataset.py:29-199]()

The `GPT2Dataset` class provides different packing implementations:
- **packed**: Default implementation that packs tokens together efficiently
- **pack_until_overflow**: Packs documents until a sequence length overflow occurs
- **unpacked**: One sample per document, useful for certain fine-tuning tasks

Each implementation has different strategies for creating samples from documents, optimizing for different training scenarios.

### Sample and Document Indexing

GPT2Dataset builds three important index arrays:

1. **doc_idx**: Maps from an index to the actual document ID
2. **sample_idx**: Contains start document index and offset for each training sample
3. **shuffle_idx**: Provides a randomized mapping for traversing samples

```python
# Simplified representation of index structure
doc_idx = [3, 7, 0, 2, 5, ...]  # Shuffled document indices
sample_idx = [                  # Each row contains [doc_index, offset]
    [0, 0],                     # First sample starts at doc 0, offset 0
    [1, 512],                   # Second sample starts at doc 1, offset 512
    # ...
]
shuffle_idx = [5, 2, 0, 3, ...]  # Randomized order to access samples
```

Sources: [megatron/data/gpt2_dataset.py:200-393]()

## Blendable Dataset

The `BlendableDataset` allows multiple datasets to be combined with specified weights.

### Blending Multiple Datasets

```mermaid
flowchart LR
    Dataset1["Dataset 1"] --> |"weight: 0.6"| BlendableDataset
    Dataset2["Dataset 2"] --> |"weight: 0.3"| BlendableDataset
    Dataset3["Dataset 3"] --> |"weight: 0.1"| BlendableDataset
    
    subgraph "BlendableDataset Internals"
        BlendableDataset --> DatasetIndex["dataset_index\n(which dataset to use)"]
        BlendableDataset --> SampleIndex["dataset_sample_index\n(which sample in dataset)"]
    end
    
    BlendableDataset --> |"__getitem__(idx)"| GetSample["Get sample from\nappropriate dataset"]
```

Sources: [megatron/data/blendable_dataset.py:29-82]()

The blending process works by:
1. Normalizing the weights across all datasets
2. Building indices that map from a global index to the specific dataset and sample index
3. During retrieval, using these mappings to fetch the appropriate sample from the right dataset

This enables training on a mixture of datasets with control over their relative importance in the training process.

## Batch Sampling and Data Loading

GPT-NeoX implements a custom distributed batch sampler to efficiently distribute data across multiple GPUs.

### Distributed Batch Sampling

```mermaid
flowchart TD
    subgraph "Data Loader Components"
        Dataset["GPT2Dataset/BlendableDataset"] --> Sampler["torch.utils.data.SequentialSampler"]
        Sampler --> BatchSampler["DistributedBatchSampler"]
        BatchSampler --> DataLoader["torch.utils.data.DataLoader"]
    end
    
    subgraph "Batch Distribution"
        DataLoader --> |"GPU 0"| Batch1["Batch 1"]
        DataLoader --> |"GPU 1"| Batch2["Batch 2"]
        DataLoader --> |"GPU N"| BatchN["Batch N"]
    end
```

Sources: [megatron/data/samplers.py:88-169](), [megatron/data/data_utils.py:31-53]()

The `DistributedBatchSampler` handles:
- Creating batches from the underlying dataset
- Distributing these batches across GPUs in a data-parallel setup
- Supporting different distribution strategies (interleaved or contiguous chunks)

### Data Loader Pipeline

```mermaid
flowchart TD
    subgraph "build_train_valid_test_data_loaders"
        Config["NeoX Args"] --> |"configure"| BuildDatasets["Build datasets"]
        BuildDatasets --> TrainDataset["Train Dataset"]
        BuildDatasets --> ValidDataset["Validation Dataset"]
        BuildDatasets --> TestDataset["Test Dataset"]
        
        TrainDataset --> |"create"| TrainLoader["Train DataLoader"]
        ValidDataset --> |"create"| ValidLoader["Validation DataLoader"]
        TestDataset --> |"create"| TestLoader["Test DataLoader"]
    end
    
    subgraph "Data Iteration"
        DataLoaders["Data Loaders"] --> |"shift_and_wrap_data_loaders()"| Iterators["Data Iterators"]
        Iterators --> TrainingLoop["Training Loop"]
    end
```

Sources: [megatron/data/data_utils.py:516-737](), [megatron/data/data_utils.py:740-801]()

The data loading pipeline in GPT-NeoX:
1. Builds train, validation, and test datasets based on configuration
2. Creates appropriate data loaders with distributed batch samplers
3. Shifts the starting point based on the current iteration (for resuming training)
4. Wraps the data loaders in iterators for efficient looping

## Advanced Data Processing Features

### Weighted Dataset Sampling

GPT-NeoX supports weighted sampling for datasets with unequal importance:

```python
# Sample weighting by number of documents
weights = weights_by_num_docs(doc_counts, alpha=0.3)
```

The `alpha` parameter controls how much to boost the probability of training on low-resource datasets. A lower alpha gives more weight to smaller datasets.

Sources: [megatron/data/data_utils.py:446-480]()

### Support for Special Training Methods

GPT-NeoX supports several specialized data formats for different training methods:

1. **Regular Language Modeling**: Standard autoregressive training
2. **Masked Language Modeling**: Training with masked tokens (labels dataset)
3. **Reward Modeling**: Training with reward signals (reward dataset)
4. **Pairwise Training (DPO)**: Training with positive and negative examples

```mermaid
flowchart LR
    subgraph "Dataset Types"
        Standard["Standard Dataset\n(text tokens)"]
        Labeled["Labeled Dataset\n(text + labels)"]
        Reward["Reward Dataset\n(text + rewards)"]
        Pairwise["Pairwise Dataset\n(positive + negative samples)"]
    end
    
    subgraph "Training Methods"
        Standard --> LM["Language Modeling"]
        Labeled --> SFT["Supervised Fine-Tuning"]
        Reward --> RM["Reward Modeling"]
        Pairwise --> DPO["Direct Preference Optimization"]
    end
```

Sources: [megatron/data/data_utils.py:56-174](), [tools/datasets/preprocess_data_with_chat_template.py:18-51]()

## Configuration Parameters

Key configuration parameters for data processing in GPT-NeoX:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `data_impl` | Data implementation type | `"mmap"` |
| `data_path` | Path to dataset | `"data/my_dataset"` |
| `train_data_paths` | List of training dataset paths | `["data/dataset1", "data/dataset2"]` |
| `train_data_weights` | Weights for training datasets | `[0.6, 0.4]` |
| `split` | Train/valid/test split ratio | `"949,50,1"` |
| `seq_length` | Sequence length for training | `2048` |
| `pack_impl` | Packing implementation | `"packed"` |
| `allow_chopped` | Allow chopping sequences | `true` |
| `weight_by_num_documents` | Weight datasets by document counts | `false` |
| `batch_size` | Global batch size | `512` |
| `train_micro_batch_size_per_gpu` | Batch size per GPU | `4` |

Sources: [configs/README.md:194-228](), [megatron/data/data_utils.py:516-737]()

## References to Other Components

The data processing system interfaces with several other components of GPT-NeoX:

1. **Tokenization**: Converts text to tokens for the indexed dataset
2. **Training Loop**: Consumes data from the data loaders
3. **Checkpointing**: Saves and loads training state, including dataset position
4. **Configuration System**: Provides parameters for data processing

For more details on these components, refer to their respective documentation pages.

Sources: [checkpointing.py:1-484]()

---

