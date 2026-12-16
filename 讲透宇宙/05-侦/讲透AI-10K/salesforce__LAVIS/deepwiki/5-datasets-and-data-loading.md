<!-- source: DeepWiki mcp.deepwiki.com · repo salesforce/LAVIS · page 5 Datasets and Data Loading · fetched 2026-11-19 -->

# Datasets and Data Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lavis/datasets/datasets/base_dataset.py](lavis/datasets/datasets/base_dataset.py)
- [lavis/datasets/datasets/coco_caption_datasets.py](lavis/datasets/datasets/coco_caption_datasets.py)
- [lavis/datasets/datasets/coco_vqa_datasets.py](lavis/datasets/datasets/coco_vqa_datasets.py)
- [lavis/datasets/datasets/image_text_pair_datasets.py](lavis/datasets/datasets/image_text_pair_datasets.py)
- [lavis/datasets/datasets/imagefolder_dataset.py](lavis/datasets/datasets/imagefolder_dataset.py)
- [lavis/datasets/datasets/multimodal_classification_datasets.py](lavis/datasets/datasets/multimodal_classification_datasets.py)
- [lavis/datasets/datasets/nlvr_datasets.py](lavis/datasets/datasets/nlvr_datasets.py)
- [lavis/datasets/datasets/retrieval_datasets.py](lavis/datasets/datasets/retrieval_datasets.py)
- [lavis/datasets/datasets/snli_ve_datasets.py](lavis/datasets/datasets/snli_ve_datasets.py)
- [lavis/datasets/datasets/vg_vqa_datasets.py](lavis/datasets/datasets/vg_vqa_datasets.py)
- [lavis/datasets/datasets/vqa_datasets.py](lavis/datasets/datasets/vqa_datasets.py)
- [lavis/tasks/captioning.py](lavis/tasks/captioning.py)

</details>



This document provides a comprehensive overview of the dataset system in LAVIS, explaining how datasets are structured, loaded, and processed for various vision-language tasks. For information about data preprocessing pipelines specifically, see [Data Processors](#5.1).

## Overview

The LAVIS dataset system provides a standardized way to access and process multimodal data (images, text, and other modalities) for training and evaluating vision-language models. The system features:

- A unified base class for all datasets
- Support for multiple data formats (JSON, CSV, JSONL)
- Standardized preprocessing through vision and text processors
- Task-specific dataset implementations for various multimodal tasks
- Seamless integration with PyTorch's DataLoader

## Dataset Architecture

The dataset architecture in LAVIS follows a class hierarchy with `BaseDataset` serving as the foundation for all dataset implementations.

```mermaid
classDiagram
    class BaseDataset {
        +vis_processor
        +text_processor
        +vis_root
        +annotation
        +__init__(vis_processor, text_processor, vis_root, ann_paths)
        +__len__()
        +collater(samples)
        +set_processors(vis_processor, text_processor)
        +_add_instance_ids()
    }
    
    class MultimodalClassificationDataset {
        +class_labels
        +_build_class_labels()
    }
    
    class VQADataset {
        +collater(samples)
    }
    
    class RetrievalDataset {
        +img_ids
        +__getitem__(index)
    }
    
    BaseDataset <|-- MultimodalClassificationDataset
    BaseDataset <|-- VQADataset
    BaseDataset <|-- RetrievalDataset
    BaseDataset <|-- ImageTextPairDataset
    
    MultimodalClassificationDataset <|-- NLVRDataset
    MultimodalClassificationDataset <|-- SNLIVisualEntialmentDataset
    
    VQADataset <|-- COCOVQADataset
    VQADataset <|-- VGVQADataset
    
    RetrievalDataset <|-- RetrievalEvalDataset
    RetrievalDataset <|-- VideoRetrievalDataset
```

Sources: [lavis/datasets/datasets/base_dataset.py](), [lavis/datasets/datasets/multimodal_classification_datasets.py](), [lavis/datasets/datasets/vqa_datasets.py](), [lavis/datasets/datasets/retrieval_datasets.py]()

## The Base Dataset

The `BaseDataset` class is the foundation of all datasets in LAVIS, implementing the PyTorch `Dataset` interface and providing common functionality:

```mermaid
flowchart TD
    A["BaseDataset.__init__()"] --> B["Load annotations from files"]
    B --> C["Setup processors"]
    C --> D["Add instance IDs"]
    
    E["BaseDataset.__getitem__(index)"] --> |"Implemented by subclasses"| F["Load image/video"]
    F --> G["Apply vis_processor"]
    G --> H["Apply text_processor"]
    H --> I["Return processed sample"]
    
    J["BaseDataset.collater(samples)"] --> K["Filter None samples"]
    K --> L["Collate by key type"]
    L --> M["Stack tensors, keep lists"]
```

The `BaseDataset` class handles:

1. **Loading annotations** from various file formats (JSON, CSV, JSONL)
2. **Processing** both visual and textual data through processors
3. **Collating** samples into batches for the DataLoader
4. **Adding instance IDs** for tracking samples

Sources: [lavis/datasets/datasets/base_dataset.py:17-75]()

## Dataset Types

LAVIS includes various task-specific dataset implementations:

### Visual Question Answering (VQA) Datasets

VQA datasets handle data where an image is paired with a question and possible answers:

```python
# Example structure of a VQA dataset sample
{
    "image": tensor,           # Processed image tensor
    "text_input": "question",  # Processed question text
    "answers": ["answer1", "answer2", ...],  # Possible answers
    "weights": [0.6, 0.4, ...],  # Answer weights based on human annotations
}
```

The specialized collation function merges answer lists across samples in a batch while maintaining information about the number of answers per sample.

Sources: [lavis/datasets/datasets/vqa_datasets.py:13-51](), [lavis/datasets/datasets/coco_vqa_datasets.py:33-62]()

### Multimodal Classification Datasets

These datasets handle classification tasks where both visual and textual inputs are used to determine a class label:

```python
# Example structure of a classification dataset sample
{
    "image": tensor,           # Processed image tensor
    "text_input": "text",      # Processed text input
    "label": 1,                # Class label as integer
    "image_id": "id",          # Image identifier
    "instance_id": "inst_0"    # Instance identifier
}
```

Examples include NLVR² (Natural Language for Visual Reasoning) and SNLI-VE (Visual Entailment).

Sources: [lavis/datasets/datasets/multimodal_classification_datasets.py:12-20](), [lavis/datasets/datasets/nlvr_datasets.py:34-94](), [lavis/datasets/datasets/snli_ve_datasets.py:31-57]()

### Retrieval Datasets

Retrieval datasets are used for image-text retrieval tasks:

```python
# Example structure of a retrieval dataset sample
{
    "image": tensor,           # Processed image tensor
    "text_input": "caption",   # Processed caption text
    "image_id": 42,            # Unique image ID (used for evaluation)
    "instance_id": "inst_0"    # Instance identifier
}
```

There are specialized evaluation datasets that prepare data differently for retrieval evaluation.

Sources: [lavis/datasets/datasets/retrieval_datasets.py:29-96]()

### Image-Text Pair Datasets

These datasets represent general image-text pairs:

```python
# Example structure of an image-text pair dataset sample
{
    "image": tensor,           # Processed image tensor
    "text_input": "caption",   # Processed text input
}
```

These are primarily used for pretraining and general-purpose tasks.

Sources: [lavis/datasets/datasets/image_text_pair_datasets.py:28-51]()

## Data Loading Process

The data loading process involves several steps:

```mermaid
sequenceDiagram
    participant User
    participant Registry as "Dataset Registry"
    participant Builder as "Dataset Builder"
    participant Dataset as "Dataset Class"
    participant Processor as "Processors"
    
    User->>Registry: load_dataset("dataset_name")
    Registry->>Builder: get_builder("dataset_name")
    Builder->>Processor: build_processors(cfg)
    Builder->>Dataset: build_dataset(processors, cfg)
    Dataset->>Dataset: Load annotations
    Dataset->>Dataset: Setup processors
    Dataset-->>Builder: Return dataset instance
    Builder-->>Registry: Return dataset with splits
    Registry-->>User: Return {'train': train_dataset, 'val': val_dataset, ...}
    
    Note over User,Dataset: Dataset usage
    User->>Dataset: dataset[idx]
    Dataset->>Dataset: Load & process sample
    Dataset-->>User: Return processed sample
```

For each data sample:

1. The dataset's `__getitem__` loads raw data (images, text)
2. Visual and textual processors transform the raw data into model-ready format
3. Data samples are collated into batches through the dataset's `collater` method

Sources: [lavis/datasets/datasets/base_dataset.py:17-75](), [lavis/datasets/datasets/coco_vqa_datasets.py:37-61](), [lavis/datasets/datasets/nlvr_datasets.py:65-88]()

## Annotation Loading

The `BaseDataset` class supports loading annotations from various file formats:

- **JSON files**: Loaded as lists or dictionaries
- **CSV/TSV files**: Loaded via pandas as dictionaries
- **JSONL files**: Loaded line by line as separate entries

This versatility allows LAVIS to support a wide range of dataset formats without requiring reformatting.

```python
# Annotation loading behavior in BaseDataset
for ann_path in ann_paths:
    if any(ext in ann_path for ext in ['csv', 'tsv']):
        # Load CSV/TSV via pandas
        df = pd.read_csv(ann_path)
        self.annotation.extend(df.to_dict(orient="records"))
    elif 'jsonl' in ann_path:
        # Load JSONL line by line
        with open(ann_path, "r") as f:
            self.annotation.extend([json.loads(line) for line in f])
    else:
        # Load JSON
        with open(ann_path, "r") as f:
            loaded = json.load(f)
            if isinstance(loaded, list):
                self.annotation.extend(loaded)
            elif isinstance(loaded, dict):
                self.annotation.extend([{"sample_id": k, **v} if isinstance(v, dict) 
                                      else {"sample_id": k, "data": v} 
                                      for k, v in loaded.items()])
```

Sources: [lavis/datasets/datasets/base_dataset.py:27-42]()

## Collation

The `collater` method in `BaseDataset` handles batching samples together:

1. Filters out `None` samples (which can occur if data loading fails)
2. Groups data by key (e.g., images, text_input, labels)
3. Stack tensors where appropriate, while keeping lists for non-tensor data

For specialized dataset types, custom collation is implemented to handle task-specific requirements. For example:

- **VQADataset**: Handles multiple answers and their weights
- **RetrievalDataset**: Manages image IDs for retrieval evaluation
- **ConcatDataset**: Special handling to collate across multiple dataset types

Sources: [lavis/datasets/datasets/base_dataset.py:53-66](), [lavis/datasets/datasets/vqa_datasets.py:17-44]()

## Processor Integration

Each dataset uses two types of processors:

1. **Vision processor** (`vis_processor`): Transforms raw images/videos to tensors
2. **Text processor** (`text_processor`): Transforms raw text to tokenized/processed format

These processors are applied in the `__getitem__` method of each dataset, ensuring that all data is properly formatted before being passed to models.

```python
# Typical processing flow in a dataset's __getitem__
image_path = os.path.join(self.vis_root, ann["image"])
image = Image.open(image_path).convert("RGB")
image = self.vis_processor(image)  # Apply vision processing

text = ann["text"]
text = self.text_processor(text)  # Apply text processing

return {"image": image, "text_input": text, ...}
```

Processors can be exchanged using the `set_processors` method, allowing for different preprocessing strategies.

Sources: [lavis/datasets/datasets/coco_vqa_datasets.py:37-61](), [lavis/datasets/datasets/retrieval_datasets.py:46-60]()

## Integration with Training

Datasets integrate with the training system through PyTorch's DataLoader. The task module builds datasets based on the configuration:

```mermaid
flowchart TD
    A["Task.build_datasets(cfg)"] --> B["Load dataset via registry"]
    B --> C["Configure dataset splits"]
    C --> D["Return {'train': train_ds, 'val': val_ds, ...}"]
    
    E["Runner.train()"] --> F["Create DataLoader with dataset"]
    F --> G["Use dataset.collater as collate_fn"]
    G --> H["Iterate through batches"]
    H --> I["Forward pass, loss, optimization"]
```

For evaluation tasks, specialized evaluation datasets may be used that provide additional functionality for computing metrics.

Sources: [lavis/tasks/captioning.py:79-99]()

## Special Dataset Features

Several datasets implement additional features:

1. **Display mixins**: Many datasets include a `displ_item` method that formats samples for visualization
2. **Data augmentation**: Some datasets (like NLVR²) implement data augmentation directly in the dataset
3. **Evaluation support**: Specialized evaluation datasets prepare data differently for evaluation

```python
# Example of display mixin in retrieval datasets
def displ_item(self, index):
    sample, ann = self.__getitem__(index), self.annotation[index]
    visual_key = "image" if "image" in ann else "video"
    
    return OrderedDict(
        {
            "file": ann[visual_key],
            "caption": ann["caption"],
            visual_key: sample[visual_key],
        }
    )
```

Sources: [lavis/datasets/datasets/retrieval_datasets.py:15-26](), [lavis/datasets/datasets/nlvr_datasets.py:19-31]()

## Conclusion

The LAVIS dataset system provides a flexible and extensible foundation for working with multimodal datasets. By standardizing the interface and providing task-specific implementations, it allows for rapid development and experimentation with vision-language models.

For information on how to extend LAVIS with new datasets, see [Adding New Datasets](#8.2).

---

