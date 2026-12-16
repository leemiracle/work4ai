<!-- source: DeepWiki mcp.deepwiki.com · repo mindspore-ai/mindspore · page 8 Dataset System · fetched 2026-11-17 -->

# Dataset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mindspore/ccsrc/minddata/dataset/api/datasets.cc](mindspore/ccsrc/minddata/dataset/api/datasets.cc)
- [mindspore/ccsrc/minddata/dataset/api/iterator.cc](mindspore/ccsrc/minddata/dataset/api/iterator.cc)
- [mindspore/ccsrc/minddata/dataset/api/python/bindings/dataset/engine/ir/datasetops/source/bindings.cc](mindspore/ccsrc/minddata/dataset/api/python/bindings/dataset/engine/ir/datasetops/source/bindings.cc)
- [mindspore/ccsrc/minddata/dataset/api/samplers.cc](mindspore/ccsrc/minddata/dataset/api/samplers.cc)
- [mindspore/ccsrc/minddata/dataset/engine/datasetops/source/CMakeLists.txt](mindspore/ccsrc/minddata/dataset/engine/datasetops/source/CMakeLists.txt)
- [mindspore/ccsrc/minddata/dataset/engine/ir/datasetops/dataset_node.h](mindspore/ccsrc/minddata/dataset/engine/ir/datasetops/dataset_node.h)
- [mindspore/ccsrc/minddata/dataset/engine/ir/datasetops/source/CMakeLists.txt](mindspore/ccsrc/minddata/dataset/engine/ir/datasetops/source/CMakeLists.txt)
- [mindspore/ccsrc/minddata/dataset/include/dataset/datasets.h](mindspore/ccsrc/minddata/dataset/include/dataset/datasets.h)
- [mindspore/ccsrc/minddata/dataset/include/dataset/samplers.h](mindspore/ccsrc/minddata/dataset/include/dataset/samplers.h)
- [mindspore/ccsrc/minddata/dataset/text/vocab.cc](mindspore/ccsrc/minddata/dataset/text/vocab.cc)
- [mindspore/ccsrc/minddata/dataset/util/json_helper.cc](mindspore/ccsrc/minddata/dataset/util/json_helper.cc)
- [tests/ut/cpp/dataset/CMakeLists.txt](tests/ut/cpp/dataset/CMakeLists.txt)
- [tests/ut/cpp/dataset/build_vocab_test.cc](tests/ut/cpp/dataset/build_vocab_test.cc)
- [tests/ut/cpp/dataset/c_api_dataset_album_test.cc](tests/ut/cpp/dataset/c_api_dataset_album_test.cc)
- [tests/ut/cpp/dataset/c_api_dataset_cifar_test.cc](tests/ut/cpp/dataset/c_api_dataset_cifar_test.cc)
- [tests/ut/cpp/dataset/c_api_dataset_clue_test.cc](tests/ut/cpp/dataset/c_api_dataset_clue_test.cc)
- [tests/ut/cpp/dataset/c_api_dataset_coco_test.cc](tests/ut/cpp/dataset/c_api_dataset_coco_test.cc)
- [tests/ut/cpp/dataset/c_api_dataset_csv_test.cc](tests/ut/cpp/dataset/c_api_dataset_csv_test.cc)
- [tests/ut/cpp/dataset/c_api_dataset_manifest_test.cc](tests/ut/cpp/dataset/c_api_dataset_manifest_test.cc)
- [tests/ut/cpp/dataset/c_api_dataset_minddata_test.cc](tests/ut/cpp/dataset/c_api_dataset_minddata_test.cc)
- [tests/ut/cpp/dataset/c_api_dataset_ops_test.cc](tests/ut/cpp/dataset/c_api_dataset_ops_test.cc)
- [tests/ut/cpp/dataset/c_api_dataset_randomdata_test.cc](tests/ut/cpp/dataset/c_api_dataset_randomdata_test.cc)
- [tests/ut/cpp/dataset/c_api_dataset_textfile_test.cc](tests/ut/cpp/dataset/c_api_dataset_textfile_test.cc)
- [tests/ut/cpp/dataset/c_api_dataset_tfrecord_test.cc](tests/ut/cpp/dataset/c_api_dataset_tfrecord_test.cc)
- [tests/ut/cpp/dataset/c_api_dataset_voc_test.cc](tests/ut/cpp/dataset/c_api_dataset_voc_test.cc)
- [tests/ut/cpp/dataset/c_api_datasets_test.cc](tests/ut/cpp/dataset/c_api_datasets_test.cc)
- [tests/ut/cpp/dataset/c_api_samplers_test.cc](tests/ut/cpp/dataset/c_api_samplers_test.cc)
- [tests/ut/data/dataset/golden/sampler_chain_manifest_repeat_result.npz](tests/ut/data/dataset/golden/sampler_chain_manifest_repeat_result.npz)
- [tests/ut/python/dataset/test_datasets_celeba.py](tests/ut/python/dataset/test_datasets_celeba.py)
- [tests/ut/python/dataset/test_datasets_imagefolder.py](tests/ut/python/dataset/test_datasets_imagefolder.py)
- [tests/ut/python/dataset/test_sampler.py](tests/ut/python/dataset/test_sampler.py)
- [tests/ut/python/dataset/test_sampler_chain.py](tests/ut/python/dataset/test_sampler_chain.py)

</details>



The MindSpore Dataset System provides a comprehensive data loading and preprocessing framework for machine learning applications. It supports loading data from various sources, applying transformations, and efficiently iterating through the data during model training and evaluation.

This document covers the core components, architecture, and functionality of the Dataset System. For information about training pipelines, see [Training Pipeline](#3.1).

## Architecture Overview

The Dataset System in MindSpore follows a data pipeline architecture where various operations can be chained together to build sophisticated data processing flows.

```mermaid
flowchart TB
    subgraph "Dataset Creation"
        Sources["Source Datasets"]
        Samplers["Samplers"]
        Sources --> DatasetObj["Dataset Object"]
        Samplers --> DatasetObj
    end
    
    subgraph "Dataset Operations"
        Map["Map (Transformations)"]
        Batch["Batch"]
        Shuffle["Shuffle"]
        Project["Project (Column Selection)"]
        Repeat["Repeat"]
        Filter["Filter"]
        Others["Other Operations"]
    end
    
    subgraph "Execution"
        Iterator["Iterator"]
        TreeBuild["Build Execution Tree"]
        GetData["Get Data Row by Row"]
    end
    
    DatasetObj --> Map
    Map --> Batch
    Batch --> Shuffle
    Shuffle --> Project
    Project --> Repeat
    Repeat --> Filter
    Filter --> Others
    
    Others --> TreeBuild
    TreeBuild --> Iterator
    Iterator --> GetData
```

Sources:
- [mindspore/ccsrc/minddata/dataset/include/dataset/datasets.h](mindspore/ccsrc/minddata/dataset/include/dataset/datasets.h)
- [mindspore/ccsrc/minddata/dataset/api/datasets.cc](mindspore/ccsrc/minddata/dataset/api/datasets.cc)
- [mindspore/ccsrc/minddata/dataset/engine/ir/datasetops/dataset_node.h](mindspore/ccsrc/minddata/dataset/engine/ir/datasetops/dataset_node.h)

## Dataset Class Hierarchy

The Dataset System is built on a hierarchy of C++ classes representing different types of datasets and operations.

```mermaid
classDiagram
    class Dataset {
        +CreateIterator()
        +GetDatasetSize()
        +GetOutputTypes()
        +GetOutputShapes()
        +GetColumnNames()
        +Map()
        +Batch()
        +Shuffle()
        +Repeat()
        +Filter()
        +Project()
        +Concat()
        +...()
    }
    
    class DatasetNode {
        +Build()
        +ValidateParams()
        +GetDatasetSize()
        +Children()
        +SetNumWorkers()
        #mappable_
        #dataset_size_
        #num_workers_
    }
    
    class MappableSourceNode {
        +Sampler()
        +SetSampler()
    }
    
    class NonMappableSourceNode {
        +SetupSamplerForCache()
        +MakeSimpleProducer()
    }
    
    DatasetNode <|-- MappableSourceNode
    DatasetNode <|-- NonMappableSourceNode
    
    class SourceDatasets {
        +Mnist()
        +Cifar10()
        +ImageFolder()
        +TFRecord()
        +...()
    }
    
    class OperationDatasets {
        +BatchDataset
        +MapDataset
        +RepeatDataset
        +ShuffleDataset
        +...()
    }
    
    Dataset --> DatasetNode : contains
    MappableSourceNode --> SourceDatasets : implementations
    NonMappableSourceNode --> SourceDatasets : implementations
    Dataset --> OperationDatasets : operations
```

Sources:
- [mindspore/ccsrc/minddata/dataset/include/dataset/datasets.h](mindspore/ccsrc/minddata/dataset/include/dataset/datasets.h)
- [mindspore/ccsrc/minddata/dataset/engine/ir/datasetops/dataset_node.h](mindspore/ccsrc/minddata/dataset/engine/ir/datasetops/dataset_node.h)

## Source Datasets

MindSpore supports numerous dataset types out of the box, categorized by their domain and usage. Source datasets are the entry points to the data pipeline.

### Image Datasets

| Dataset | Description | Key Features |
|---------|-------------|--------------|
| `ImageFolder` | Generic folder-based image dataset | Automatically labels based on subfolder names |
| `Mnist` | MNIST handwritten digits | Grayscale 28×28 images |
| `Cifar10` | CIFAR-10 image classification | 10 classes, 60,000 32×32 color images |
| `Cifar100` | CIFAR-100 image classification | 100 classes, 60,000 32×32 color images |
| `CelebA` | Celebrity faces with attributes | Face attributes, landmarks, identity info |
| `VOC` | PASCAL VOC dataset | Object detection, segmentation |
| `COCO` | Common Objects in Context | Object detection, segmentation, captioning |

### Text Datasets

| Dataset | Description | Key Features |
|---------|-------------|--------------|
| `TextFile` | Generic text file dataset | Line-by-line processing |
| `IMDB` | Movie reviews sentiment analysis | Positive/negative sentiment |
| `CLUE` | Chinese Language Understanding | Multiple Chinese NLP tasks |
| `WikiText` | Wikipedia text | Long-form text documents |

### Structured Data Datasets

| Dataset | Description | Key Features |
|---------|-------------|--------------|
| `CSV` | Comma-separated values | Custom delimiters, column types |
| `TFRecord` | TensorFlow's data format | Requires schema for parsing |
| `MindData` | MindSpore's own data format | High-performance data storage |
| `Manifest` | JSON-based manifest files | Flexible annotation format |

Sources:
- [mindspore/ccsrc/minddata/dataset/engine/ir/datasetops/source/CMakeLists.txt](mindspore/ccsrc/minddata/dataset/engine/ir/datasetops/source/CMakeLists.txt)
- [mindspore/ccsrc/minddata/dataset/engine/datasetops/source/CMakeLists.txt](mindspore/ccsrc/minddata/dataset/engine/datasetops/source/CMakeLists.txt)
- [tests/ut/cpp/dataset/c_api_datasets_test.cc](tests/ut/cpp/dataset/c_api_datasets_test.cc)

## Samplers

Samplers control how data is extracted from source datasets, enabling strategies like random sampling, sequential processing, or distributed training.

```mermaid
classDiagram
    class Sampler {
        +AddChild()
        #Parse()
        #BuildChildren()
    }
    
    class SamplerObj {
        +GetNextSample()
        +Reset()
        +AddChildSampler()
    }
    
    Sampler <|-- DistributedSampler
    Sampler <|-- PKSampler
    Sampler <|-- RandomSampler
    Sampler <|-- SequentialSampler
    Sampler <|-- SubsetSampler
    Sampler <|-- SubsetRandomSampler
    Sampler <|-- WeightedRandomSampler
    
    class DistributedSampler {
        +num_shards_
        +shard_id_
        +shuffle_
    }
    
    class RandomSampler {
        +replacement_
        +num_samples_
    }
    
    class SequentialSampler {
        +start_index_
        +num_samples_
    }
    
    Sampler -- SamplerObj : creates
    SamplerObj <|-- DistributedSamplerObj
    SamplerObj <|-- PKSamplerObj
    SamplerObj <|-- RandomSamplerObj
    SamplerObj <|-- SequentialSamplerObj
```

### Common Samplers

- **SequentialSampler**: Samples elements sequentially from start_index
- **RandomSampler**: Samples elements randomly with or without replacement
- **DistributedSampler**: For distributed training, samples a subset of the data for each worker
- **PKSampler**: Samples K elements for each P class
- **SubsetSampler**: Samples from a specified subset of indices
- **WeightedRandomSampler**: Random sampling with probabilities proportional to weights

Sources:
- [mindspore/ccsrc/minddata/dataset/include/dataset/samplers.h](mindspore/ccsrc/minddata/dataset/include/dataset/samplers.h)
- [mindspore/ccsrc/minddata/dataset/api/samplers.cc](mindspore/ccsrc/minddata/dataset/api/samplers.cc)
- [tests/ut/cpp/dataset/c_api_samplers_test.cc](tests/ut/cpp/dataset/c_api_samplers_test.cc)
- [tests/ut/python/dataset/test_sampler.py](tests/ut/python/dataset/test_sampler.py)

## Dataset Operations

Operations transform or manipulate datasets to prepare data for model training. These operations form a pipeline where each one produces a new dataset that can be further processed.

### Core Operations

```mermaid
flowchart TB
    subgraph "Source Datasets"
        ImageFolder["ImageFolder"]
        Mnist["Mnist"]
        CSV["CSV"]
        TFRecord["TFRecord"]
    end
    
    subgraph "Transformation Operations"
        Map["Map\n(Apply transformations)"]
        Batch["Batch\n(Group samples)"]
        Repeat["Repeat\n(Repeat dataset)"]
        Shuffle["Shuffle\n(Randomize order)"]
        Project["Project\n(Select columns)"]
        Rename["Rename\n(Rename columns)"]
        Filter["Filter\n(Filter samples)"]
    end
    
    subgraph "Combination Operations"
        Concat["Concat\n(Append datasets)"]
        Zip["Zip\n(Combine datasets)"]
    end
    
    ImageFolder --> Map
    Mnist --> Map
    CSV --> Map
    TFRecord --> Map
    
    Map --> Batch
    Batch --> Repeat
    Repeat --> Shuffle
    
    Map --> Project
    Project --> Rename
    Rename --> Filter
    
    Map --> Concat
    Batch --> Zip
```

#### Map Operation

The `Map` operation applies transformations (e.g., decode, resize, normalize) to dataset rows.

```cpp
// Create a decode operation
std::shared_ptr<TensorTransform> decode_op = std::make_shared<vision::Decode>();

// Apply the decode operation to the "image" column
ds = ds->Map({decode_op}, {"image"});
```

#### Batch Operation

The `Batch` operation combines multiple dataset rows into a single batch.

```cpp
// Create a batch of size 32, dropping the remainder
ds = ds->Batch(32, true);
```

#### Shuffle Operation

The `Shuffle` operation randomizes the order of dataset rows.

```cpp
// Shuffle the dataset with a buffer size of 1000
ds = ds->Shuffle(1000);
```

#### Repeat Operation

The `Repeat` operation repeats the dataset a specified number of times.

```cpp
// Repeat the dataset 10 times
ds = ds->Repeat(10);
```

Sources:
- [mindspore/ccsrc/minddata/dataset/include/dataset/datasets.h:396-416](mindspore/ccsrc/minddata/dataset/include/dataset/datasets.h:396-416)
- [mindspore/ccsrc/minddata/dataset/api/datasets.cc:417-515](mindspore/ccsrc/minddata/dataset/api/datasets.cc:417-515)
- [tests/ut/cpp/dataset/c_api_dataset_ops_test.cc](tests/ut/cpp/dataset/c_api_dataset_ops_test.cc)

## Iterators

Iterators provide a mechanism to traverse and retrieve data from the dataset. Once an iterator is created, it builds and launches the execution tree for the dataset pipeline.

```mermaid
classDiagram
    class Iterator {
        +GetNextRow()
        +Stop()
        -BuildAndLaunchTree()
        -consumer_
        -runtime_context_
    }
    
    class PullIterator {
        +GetNextRow()
        +GetRows()
        -BuildAndLaunchTree()
        -pull_consumer_
    }
    
    class TreeConsumer {
        +GetNextAsMap()
        +GetNextAsVector()
    }
    
    class PullBasedTreeConsumer {
        +GetNextAsMap()
        +GetNextAsVector()
    }
    
    Iterator o-- TreeConsumer : uses
    PullIterator o-- PullBasedTreeConsumer : uses
```

### Iterator Types

- **Iterator**: Standard iterator for traversing the dataset
- **PullIterator**: Pull-based iterator for scenarios that require direct control over iteration

### Creating and Using Iterators

```cpp
// Create an iterator
std::shared_ptr<Iterator> iter = ds->CreateIterator();

// Get data row by row
std::unordered_map<std::string, mindspore::MSTensor> row;
ASSERT_OK(iter->GetNextRow(&row));

// Process the data
while (row.size() != 0) {
    auto image = row["image"];
    auto label = row["label"];
    // Process image and label
    ASSERT_OK(iter->GetNextRow(&row));
}

// Stop the iterator when done
iter->Stop();
```

Sources:
- [mindspore/ccsrc/minddata/dataset/api/iterator.cc](mindspore/ccsrc/minddata/dataset/api/iterator.cc)
- [mindspore/ccsrc/minddata/dataset/include/dataset/iterator.h](mindspore/ccsrc/minddata/dataset/include/dataset/iterator.h)

## Dataset Building Process

When a dataset pipeline is constructed, it builds an Intermediate Representation (IR) tree of dataset nodes, which is then converted to an execution tree when an iterator is created.

```mermaid
flowchart TB
    subgraph "Dataset Creation Phase"
        DatasetConstructors["Dataset Constructors\n(Mnist, ImageFolder, etc.)"]
        Operations["Dataset Operations\n(Map, Batch, Shuffle, etc.)"]
        IRTree["IR Tree\n(DatasetNode hierarchy)"]
        
        DatasetConstructors --> Operations
        Operations --> IRTree
    end
    
    subgraph "Execution Phase"
        Iterator["Iterator Creation"]
        ExecutionTree["Execution Tree"]
        TreeBuild["Build and Launch Tree"]
        Data["Data Processing and Retrieval"]
        
        Iterator --> TreeBuild
        TreeBuild --> ExecutionTree
        ExecutionTree --> Data
    end
    
    IRTree --> Iterator
```

### Dataset Node Hierarchy

The dataset IR tree consists of:

- **Source Nodes**: Leaf nodes that provide the initial data (e.g., MnistNode, ImageFolderNode)
- **Operation Nodes**: Non-leaf nodes that transform data (e.g., MapNode, BatchNode, ShuffleNode)
- **Root Node**: The final node representing the complete dataset pipeline

### Execution Flow

1. User creates a dataset using source constructors (e.g., `Mnist()`, `ImageFolder()`)
2. User applies operations to the dataset (e.g., `Map()`, `Batch()`, `Shuffle()`)
3. Each operation creates a new node in the IR tree
4. User creates an iterator from the final dataset
5. The iterator builds and launches the execution tree
6. Data flows through the execution tree as the user retrieves rows from the iterator

Sources:
- [mindspore/ccsrc/minddata/dataset/api/datasets.cc:174-203](mindspore/ccsrc/minddata/dataset/api/datasets.cc:174-203)
- [mindspore/ccsrc/minddata/dataset/engine/ir/datasetops/dataset_node.h:183-408](mindspore/ccsrc/minddata/dataset/engine/ir/datasetops/dataset_node.h:183-408)

## Example Usage

Here's a complete example demonstrating how to use the Dataset System:

### Basic Dataset Pipeline

```cpp
// Create a MNIST dataset
std::string folder_path = "/path/to/mnist_data/";
std::shared_ptr<Dataset> ds = Mnist(folder_path, "all", std::make_shared<RandomSampler>(false, 10));

// Apply shuffle operation
ds = ds->Shuffle(4);

// Apply map operation to decode images
std::shared_ptr<TensorTransform> decode_op = std::make_shared<vision::Decode>();
ds = ds->Map({decode_op}, {"image"});

// Batch the dataset
ds = ds->Batch(2);

// Repeat the dataset
ds = ds->Repeat(2);

// Create an iterator
std::shared_ptr<Iterator> iter = ds->CreateIterator();

// Iterate the dataset and get each row
std::unordered_map<std::string, mindspore::MSTensor> row;
ASSERT_OK(iter->GetNextRow(&row));

uint64_t i = 0;
while (row.size() != 0) {
    i++;
    auto image = row["image"];
    auto label = row["label"];
    
    // Process the data
    std::cout << "Tensor image shape: " << image.Shape() << std::endl;
    std::cout << "Label: " << label.Data() << std::endl;
    
    ASSERT_OK(iter->GetNextRow(&row));
}

// Terminate the iterator
iter->Stop();
```

### Using Schema

```cpp
// Create a schema
std::shared_ptr<SchemaObj> schema = Schema();
ASSERT_OK(schema->add_column("image", mindspore::DataType::kNumberTypeUInt8, {28, 28, 1}));
ASSERT_OK(schema->add_column("label", mindspore::DataType::kNumberTypeUInt8, {1}));

// Apply schema to a TFRecord dataset
std::string file_path = "/path/to/data.tfrecord";
std::shared_ptr<Dataset> ds = TFRecord({file_path}, schema, {"image", "label"}, 0);
```

Sources:
- [tests/ut/cpp/dataset/c_api_dataset_ops_test.cc:139-198](tests/ut/cpp/dataset/c_api_dataset_ops_test.cc:139-198)
- [tests/ut/cpp/dataset/c_api_dataset_randomdata_test.cc:30-73](tests/ut/cpp/dataset/c_api_dataset_randomdata_test.cc:30-73)
- [tests/ut/cpp/dataset/c_api_dataset_manifest_test.cc:60-113](tests/ut/cpp/dataset/c_api_dataset_manifest_test.cc:60-113)

## Advanced Features

### Data Sampling for Distributed Training

For distributed training scenarios, you can use `DistributedSampler` to partition the dataset across multiple workers:

```cpp
// Create a distributed sampler with 4 shards, current worker is shard 0
std::shared_ptr<Sampler> sampler = std::make_shared<DistributedSampler>(4, 0, true);

// Create a dataset with the distributed sampler
std::shared_ptr<Dataset> ds = ImageFolder(folder_path, false, sampler);
```

### Custom Transformations

You can create custom transformations by implementing the `TensorTransform` interface:

```cpp
class MyTransform : public TensorTransform {
public:
    MyTransform() {}
    
protected:
    std::shared_ptr<TensorOperation> Parse() override {
        return std::make_shared<transforms::PreBuiltOperation>(std::make_shared<MyOp>());
    }
};

class MyOp : public TensorOp {
public:
    Status Compute(const std::shared_ptr<Tensor> &input, std::shared_ptr<Tensor> *output) override {
        // Custom transformation logic
        return Status::OK();
    }
};
```

Sources:
- [tests/ut/cpp/dataset/c_api_dataset_ops_test.cc:29-90](tests/ut/cpp/dataset/c_api_dataset_ops_test.cc:29-90)
- [tests/ut/cpp/dataset/c_api_samplers_test.cc:162-190](tests/ut/cpp/dataset/c_api_samplers_test.cc:162-190)
- [tests/ut/python/dataset/test_sampler_chain.py](tests/ut/python/dataset/test_sampler_chain.py)

## Performance Considerations

- **Number of Workers**: Use `SetNumWorkers()` to specify the number of threads for parallel processing
- **Prefetching**: Dataset operations automatically prefetch data to minimize waiting time
- **Caching**: Some datasets support caching to reduce I/O operations
- **Batch Size**: Choose appropriate batch sizes to optimize memory usage and computation efficiency

```cpp
// Set the number of worker threads to 8
ds = ds->SetNumWorkers(8);
```

Sources:
- [mindspore/ccsrc/minddata/dataset/include/dataset/datasets.h:125-134](mindspore/ccsrc/minddata/dataset/include/dataset/datasets.h:125-134)
- [tests/ut/cpp/dataset/c_api_dataset_randomdata_test.cc:161-190](tests/ut/cpp/dataset/c_api_dataset_randomdata_test.cc:161-190)

---

