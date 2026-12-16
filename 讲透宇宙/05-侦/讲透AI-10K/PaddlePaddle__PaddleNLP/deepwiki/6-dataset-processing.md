<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleNLP · page 6 Dataset Processing · fetched 2026-11-19 -->

# Dataset Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/requirements.txt](docs/requirements.txt)
- [paddlenlp/datasets/cote.py](paddlenlp/datasets/cote.py)
- [paddlenlp/datasets/dataset.py](paddlenlp/datasets/dataset.py)
- [paddlenlp/datasets/seabsa16.py](paddlenlp/datasets/seabsa16.py)
- [paddlenlp/server/predictor.py](paddlenlp/server/predictor.py)
- [paddlenlp/taskflow/dialogue.py](paddlenlp/taskflow/dialogue.py)
- [paddlenlp/taskflow/multimodal_feature_extraction.py](paddlenlp/taskflow/multimodal_feature_extraction.py)
- [paddlenlp/taskflow/text_similarity.py](paddlenlp/taskflow/text_similarity.py)
- [paddlenlp/transformers/semantic_search/modeling.py](paddlenlp/transformers/semantic_search/modeling.py)
- [tests/dataset/test_iter_datasets.py](tests/dataset/test_iter_datasets.py)
- [tests/taskflow/test_text_similarity.py](tests/taskflow/test_text_similarity.py)

</details>



This page explains the dataset processing system in PaddleNLP, which provides flexible APIs for loading, transforming, and working with NLP datasets. The system supports both random-access (map-style) and sequential-access (iterable-style) datasets, along with various operations for data transformation and preprocessing.

Sources: [paddlenlp/datasets/dataset.py:44-44]()

## System Overview

PaddleNLP's dataset processing system is built around two main dataset classes and a flexible loading mechanism:

```mermaid
flowchart TD
    subgraph "Dataset Types"
        MapDataset["MapDataset\n(Random Access)"]
        IterDataset["IterDataset\n(Sequential Access)"]
    end
    
    subgraph "Dataset Loading"
        LoadDataset["load_dataset()"]
        DatasetBuilder["DatasetBuilder"]
        CustomDataset["Custom Reading Function"]
        HFDataset["Hugging Face Datasets"]
    end
    
    subgraph "Processing Operations"
        Map["map()"]
        Filter["filter()"] 
        Shard["shard()"]
    end
    
    LoadDataset --> |"Built-in datasets"| DatasetBuilder
    LoadDataset --> |"Custom function"| CustomDataset
    LoadDataset --> |"External library"| HFDataset
    
    DatasetBuilder --> |"lazy=False"| MapDataset
    DatasetBuilder --> |"lazy=True"| IterDataset
    CustomDataset --> |"Create"| MapDataset
    CustomDataset --> |"Create"| IterDataset
    HFDataset --> |"Convert"| MapDataset
    HFDataset --> |"Convert"| IterDataset
    
    MapDataset --> Map
    MapDataset --> Filter
    MapDataset --> Shard
    
    IterDataset --> Map
    IterDataset --> Filter
    IterDataset --> Shard
```

Sources: [paddlenlp/datasets/dataset.py:44-44](), [paddlenlp/datasets/dataset.py:154-185](), [paddlenlp/datasets/dataset.py:234-234](), [paddlenlp/datasets/dataset.py:400-400](), [paddlenlp/datasets/dataset.py:520-520]()

## Dataset Types

PaddleNLP provides two main types of datasets, each optimized for different use cases:

### MapDataset

`MapDataset` is a map-style dataset implementation that wraps data objects supporting the `__getitem__` and `__len__` methods. It provides random access to data samples via indexing and is suitable for scenarios where you need to:

- Access data samples randomly
- Support multi-process data loading
- Store the entire dataset in memory for faster access

```python
# Example: Creating a MapDataset
from paddlenlp.datasets import MapDataset
data = [{"text": "Hello, world!", "label": 1}, {"text": "PaddleNLP is great", "label": 0}]
dataset = MapDataset(data)
sample = dataset[0]  # Random access via indexing
```

Sources: [paddlenlp/datasets/dataset.py:236-397]()

### IterDataset

`IterDataset` is an iterable-style dataset that wraps objects implementing the `__iter__` method. It provides sequential access to data samples via iteration and is suitable for:

- Processing large datasets that don't fit in memory
- Stream-based data loading
- Online generation of data samples

```python
# Example: Creating an IterDataset
from paddlenlp.datasets import IterDataset
data_generator = ({"text": f"Sample {i}", "label": i % 2} for i in range(1000))
dataset = IterDataset(data_generator)
for sample in dataset:  # Sequential access via iteration
    process(sample)
```

Sources: [paddlenlp/datasets/dataset.py:400-517]()

### Comparison

| Feature | MapDataset | IterDataset |
|---------|------------|-------------|
| Access Pattern | Random (via indexing) | Sequential (via iteration) |
| Memory Usage | Stores all data in memory | Can stream data on-the-fly |
| Multi-processing | Fully supported | Limited support |
| Shuffling | Efficient | Requires materialization |
| Suitable For | Smaller datasets, random batch sampling | Large datasets, streaming processing |

Sources: [paddlenlp/datasets/dataset.py:236-517]()

## Loading Datasets

The `load_dataset` function is the primary entry point for loading datasets in PaddleNLP. It supports multiple data sources with a unified API.

```mermaid
flowchart TD
    Start["load_dataset()"] --> IsCustomFunc{"Is path_or_read_func\na function?"}
    
    IsCustomFunc -->|"Yes"| CustomMode["Custom Mode\nSimpleBuilder"]
    IsCustomFunc -->|"No"| ImportClass{"Try to import\ndataset class"}
    
    ImportClass -->|"Success"| BuiltInMode["Built-in Mode\nDatasetBuilder"]
    ImportClass -->|"Fail"| HFMode["HuggingFace Mode\nload_from_hf()"]
    
    CustomMode --> ReturnDataset["Return Dataset(s)"]
    BuiltInMode --> ReturnDataset
    HFMode --> ReturnDataset
    
    subgraph "Built-in Mode Details"
        BuiltInMode --> GetData["_get_data()\nDownload & prepare data"]
        GetData --> ReadData["_read()\nRead data into examples"]
        ReadData --> ConvertLabels["Convert labels to IDs"]
    end
    
    subgraph "Return Types"
        ReturnDataset --> MapDS["MapDataset"]
        ReturnDataset --> IterDS["IterDataset"]
        ReturnDataset --> DatasetTuple["DatasetTuple\n(multiple splits)"]
    end
```

Sources: [paddlenlp/datasets/dataset.py:154-233](), [paddlenlp/datasets/dataset.py:540-623]()

### Using Built-in Datasets

PaddleNLP provides many built-in datasets that can be loaded with a simple name reference:

```python
from paddlenlp.datasets import load_dataset

# Load a built-in dataset
train_ds, dev_ds, test_ds = load_dataset('glue', 'sst-2', splits=['train', 'dev', 'test'])

# Dataset with a specific configuration
train_ds = load_dataset('cote', 'dp', splits='train')
```

Built-in datasets are implemented using the `DatasetBuilder` class, which handles:
- Downloading and caching data files
- Reading and parsing the data
- Converting labels to indices
- Returning the appropriate dataset type

Sources: [paddlenlp/datasets/dataset.py:520-766](), [paddlenlp/datasets/cote.py:26-106](), [paddlenlp/datasets/seabsa16.py:26-100]()

### Using Custom Data

You can create datasets from custom data sources by providing a reading function:

```python
from paddlenlp.datasets import load_dataset

# Define a custom reading function
def read_custom_data():
    data = [{"text": f"Sample {i}", "label": i % 2} for i in range(100)]
    return data

# Load as MapDataset
map_ds = load_dataset(read_custom_data, lazy=False)

# Load as IterDataset
iter_ds = load_dataset(read_custom_data, lazy=True)
```

Sources: [paddlenlp/datasets/dataset.py:186-198](), [paddlenlp/datasets/dataset.py:769-788]()

### Using Hugging Face Datasets

PaddleNLP seamlessly integrates with Hugging Face's datasets library:

```python
from paddlenlp.datasets import load_dataset

# Load a dataset from Hugging Face
dataset = load_dataset('glue', 'mrpc')

# Load a dataset with specific splits
train_ds, test_ds = load_dataset('squad', splits=['train', 'test'])
```

When a dataset is not found in PaddleNLP's built-in datasets, it attempts to load it from Hugging Face and convert it to PaddleNLP's dataset format.

Sources: [paddlenlp/datasets/dataset.py:113-151](), [paddlenlp/datasets/dataset.py:203-206]()

## Dataset Processing Operations

Both `MapDataset` and `IterDataset` provide methods for data transformation and processing:

```mermaid
flowchart LR
    subgraph "MapDataset Operations"
        direction TB
        MapDS["MapDataset"] --> MapMap["map(fn, lazy, batched, num_workers)"]
        MapDS --> MapFilter["filter(fn, num_workers)"]
        MapDS --> MapShard["shard(num_shards, index, contiguous)"]
    end
    
    subgraph "IterDataset Operations"
        direction TB
        IterDS["IterDataset"] --> IterMap["map(fn)"]
        IterDS --> IterFilter["filter(fn)"]
        IterDS --> IterShard["shard(num_shards, index)"]
        IterDS --> IterSkip["skip(n)"]
    end
    
    subgraph "Pipeline Example"
        RawDS["Dataset"] --> |"1. Filter"| FilteredDS["Filtered Dataset"]
        FilteredDS --> |"2. Map"| ProcessedDS["Processed Dataset"] 
        ProcessedDS --> |"3. Shard"| ShardedDS["Sharded Dataset"]
    end
```

Sources: [paddlenlp/datasets/dataset.py:236-517]()

### Map Operation

The `map` operation applies a function to each example in the dataset:

```python
# Apply preprocessing to each example
def preprocess_fn(example):
    return {
        "input_ids": tokenizer(example["text"]),
        "labels": example["label"]
    }

# Apply to MapDataset
processed_dataset = dataset.map(preprocess_fn)

# Apply with batching for efficiency
batched_dataset = dataset.map(preprocess_fn, batched=True)

# Apply with multiprocessing for speed
parallel_dataset = dataset.map(preprocess_fn, num_workers=4)
```

For `MapDataset`, the `map` operation supports:
- Lazy mode: Transformations are applied on-demand
- Batched mode: Process multiple examples at once
- Multi-processing: Parallel processing across multiple workers

For `IterDataset`, the `map` operation is always lazy, applying the transformation as examples are iterated.

Sources: [paddlenlp/datasets/dataset.py:351-397](), [paddlenlp/datasets/dataset.py:506-517]()

### Filter Operation

The `filter` operation selects examples based on a predicate function:

```python
# Keep only examples with positive labels
def filter_fn(example):
    return example["label"] > 0

# Apply to dataset
filtered_dataset = dataset.filter(filter_fn)

# Apply with multiprocessing (MapDataset only)
parallel_filtered = dataset.filter(filter_fn, num_workers=4)
```

For `MapDataset`, filtering supports multi-processing for faster execution.
For `IterDataset`, filtering is applied lazily during iteration.

Sources: [paddlenlp/datasets/dataset.py:278-311](), [paddlenlp/datasets/dataset.py:465-477]()

### Shard Operation

The `shard` operation splits a dataset into parts for distributed training:

```python
# For worker 0 of 4
worker_dataset = dataset.shard(num_shards=4, index=0)
```

Both dataset types support different sharding strategies:
- `MapDataset`: Can use contiguous or modulo-based sharding
- `IterDataset`: Uses modulo-based sharding during iteration

Sources: [paddlenlp/datasets/dataset.py:313-349](), [paddlenlp/datasets/dataset.py:479-504](), [tests/dataset/test_iter_datasets.py:22-34]()

### Skip Operation (IterDataset Only)

The `IterDataset` provides a `skip` operation to skip the first N examples:

```python
# Skip the first 10 examples
skipped_dataset = iter_dataset.skip(10)
```

This is useful for resuming iteration or implementing pagination.

Sources: [paddlenlp/datasets/dataset.py:459-463](), [tests/dataset/test_iter_datasets.py:22-34]()

## Integration with Training and Applications

The dataset processing system integrates with other components in PaddleNLP:

```mermaid
flowchart TD
    subgraph "Dataset System"
        LoadDS["load_dataset()"]
        MapDS["MapDataset"]
        IterDS["IterDataset"]
    end
    
    subgraph "Training"
        Trainer["Trainer"]
        DataCollator["DataCollator"]
    end
    
    subgraph "Applications"
        Taskflow["Taskflow API"]
        TextSimilarity["TextSimilarityTask"]
        Dialogue["DialogueTask"]
        FeatureExtraction["MultimodalFeatureExtractionTask"]
    end
    
    LoadDS --> MapDS
    LoadDS --> IterDS
    
    MapDS --> |"batch_sampler"| Trainer
    IterDS --> |"batch_sampler"| Trainer
    
    MapDS --> DataCollator
    IterDS --> DataCollator
    
    MapDS --> Taskflow
    IterDS --> Taskflow
    
    Taskflow --> TextSimilarity
    Taskflow --> Dialogue
    Taskflow --> FeatureExtraction
    
    subgraph "Data Processing Functions"
        Pad["Pad"]
        Tuple["Tuple"]
        Tokenizer["Tokenizer"]
    end
    
    DataCollator --> Pad
    TextSimilarity --> Pad
    Dialogue --> Pad
    
    TextSimilarity --> Tuple
    Dialogue --> Tuple
```

Sources: [paddlenlp/taskflow/text_similarity.py:52-352](), [paddlenlp/taskflow/dialogue.py:54-370](), [paddlenlp/taskflow/multimodal_feature_extraction.py:61-464]()

### Text Similarity Processing

The Text Similarity task demonstrates how datasets are processed for specific applications:

```python
# From paddlenlp/taskflow/text_similarity.py
def _preprocess(self, inputs):
    """
    Transform the raw text to the model inputs, two steps involved:
       1) Transform the raw text to token ids.
       2) Generate the other model inputs from the raw text and token ids.
    """
    inputs = self._check_input_text(inputs)
    
    examples = []
    for data in inputs:
        text1, text2 = data[0], data[1]
        # Process text pair
        encoded_inputs = self._tokenizer(text=text1, text_pair=text2, max_length=self._max_length)
        examples.append((encoded_inputs["input_ids"], encoded_inputs["token_type_ids"]))

    # Batch examples
    batches = [examples[idx : idx + self._batch_size] for idx in range(0, len(examples), self._batch_size)]
    
    # Define batchify function using data processing operations
    batchify_fn = lambda samples, fn=Tuple(
        Pad(axis=0, pad_val=self._tokenizer.pad_token_id, dtype="int64"),  # input ids
        Pad(axis=0, pad_val=self._tokenizer.pad_token_type_id, dtype="int64"),  # token type ids
    ): [data for data in fn(samples)]
    
    outputs = {}
    outputs["data_loader"] = batches
    outputs["text"] = inputs
    self._batchify_fn = batchify_fn
    return outputs
```

This shows how raw text inputs are:
1. Validated and structured
2. Tokenized and encoded
3. Batched and padded
4. Processed with data operations like `Pad` and `Tuple`

Sources: [paddlenlp/taskflow/text_similarity.py:221-267]()

### Semantic Search

PaddleNLP provides specialized models for semantic search, which rely on dataset processing for working with text pairs:

```python
from paddlenlp.transformers import ErnieDualEncoder

# Create model for computing text embeddings
model = ErnieDualEncoder("rocketqa-zh-dureader-query-encoder", "rocketqa-zh-dureader-para-encoder")

# Get embeddings for semantic search
query_embedding = model.get_pooled_embedding(**tokenized_query_inputs)
title_embedding = model.get_pooled_embedding(**tokenized_title_inputs, is_query=False)

# Compute similarity
similarity = paddle.sum(query_embedding * title_embedding, axis=-1)
```

The `ErnieDualEncoder` class provides a framework for encoding queries and documents for retrieval tasks, while the `ErnieCrossEncoder` provides direct similarity scoring between text pairs.

Sources: [paddlenlp/transformers/semantic_search/modeling.py:53-229](), [paddlenlp/transformers/semantic_search/modeling.py:232-312]()

## Best Practices

Here are some recommendations for working with the dataset processing system:

1. **Choose the Right Dataset Type**
   - Use `MapDataset` for smaller datasets that fit in memory
   - Use `IterDataset` for large datasets or streaming scenarios

2. **Optimize Data Processing Pipelines**
   - Use `batched=True` with `map` for more efficient processing
   - Use `num_workers` to parallelize data processing
   - Apply heavier transformations late in the pipeline to minimize work

3. **Caching and Reuse**
   - Consider saving processed datasets to disk for reuse
   - Use `lazy=True` for initial exploration and `lazy=False` for training

4. **Memory Management**
   - For large datasets, process data in chunks
   - Use streaming with `IterDataset` to avoid OOM errors
   - Apply filtering early to reduce memory requirements

Sources: [paddlenlp/datasets/dataset.py:154-185](), [paddlenlp/datasets/dataset.py:351-397](), [paddlenlp/datasets/dataset.py:520-623]()

## Related Systems

- For information about training with datasets, see Training System (#3)
- For information about text generation functions, see Text Generation (#7)
- For information about using datasets with specific tasks, see Taskflow API (#5)

---

