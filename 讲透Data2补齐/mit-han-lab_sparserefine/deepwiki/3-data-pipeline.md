<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/sparserefine · page 3 Data Pipeline · fetched 2026-11-22 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/data/cityscapes.yaml](configs/data/cityscapes.yaml)
- [sparserefine/datasets/__init__.py](sparserefine/datasets/__init__.py)

</details>



The data pipeline in SparseRefine is responsible for loading datasets, consuming baseline segmentation logits, and applying various augmentations to prepare the data for model training and evaluation. This section provides a high-level overview of these processes, with detailed explanations available in dedicated child pages.

The pipeline begins with dataset-specific loading, which handles file discovery, label parsing, and the integration of pre-computed baseline logits. Following this, a series of transformations and augmentations are applied to the raw data and logits to enhance model robustness and generalization. Finally, the processed data is organized into `DataLoader` instances for efficient batching and delivery to the training loop.

## Cityscapes Dataset

The `Cityscapes` dataset class [sparserefine/datasets/__init__.py:1]() is central to handling the Cityscapes dataset within SparseRefine. It manages the discovery of image and label files, as well as the loading of pre-computed baseline segmentation logits. The configuration for the `Cityscapes` dataset, including its root directory and the location of baseline predictions, is defined in `configs/data/cityscapes.yaml` [configs/data/cityscapes.yaml:9-11, 18-21](). This class is responsible for constructing the item dictionary that the model expects, which includes input images, ground truth labels, and baseline logits.

For details on how the `Cityscapes` dataset class handles file discovery, label and logit loading, and the specific format of the item dictionary, see [Cityscapes Dataset](#3.1).

Sources:
- [configs/data/cityscapes.yaml:9-11, 18-21]()
- [sparserefine/datasets/__init__.py:1]()

## Transforms and Augmentation

Data augmentation is a crucial step in the SparseRefine pipeline to improve model performance and generalization. A suite of transformations, including `Resize`, `RandomCrop`, `RandomFlip`, `PhotoMetricDistortion`, `Normalize`, and `Pad`, are applied to the input images and their corresponding segmentation masks and logits. These transformations are carefully designed to operate consistently across all relevant fields, adhering to a `seg_fields` convention to ensure proper synchronization.

For a comprehensive explanation of each transformation, their parameters, and how they are applied to maintain consistency across images, labels, and logits, see [Transforms and Augmentation](#3.2).

Sources:
- None

## DataModule and Loaders

The `LightningDataModule` [configs/data/cityscapes.yaml:7, 17]() serves as a wrapper around the dataset and `DataLoader` instances, providing a structured way to manage the data pipeline for training, validation, and testing. It encapsulates the configuration for both training and validation `DataLoader`s, including batch size, number of workers, and shuffling behavior [configs/data/cityscapes.yaml:13-15, 23-25](). This abstraction simplifies the integration of the data pipeline with the PyTorch Lightning training framework.

For more information on the `LightningDataModule`'s role, how `DataLoader`s are configured, and their interaction with the overall training system, see [DataModule and Loaders](#3.3).

Sources:
- [configs/data/cityscapes.yaml:7, 13-15, 17, 23-25]()

### Data Pipeline Overview

```mermaid
graph TD
    subgraph "Data Pipeline"
        A[Raw Cityscapes Data] --> B{Cityscapes Dataset Class};
        B --> C{Baseline Logits};
        C --> D[Item Dictionary];
        D --> E{Transforms & Augmentations};
        E --> F[Augmented Item Dictionary];
        F --> G[DataLoader (Train/Val)];
        G --> H[LightningDataModule];
        H --> I[Model Training/Validation];
    end

    style A fill:#fff,stroke:#333,stroke-width:2px;
    style B fill:#fff,stroke:#333,stroke-width:2px;
    style C fill:#fff,stroke:#333,stroke-width:2px;
    style D fill:#fff,stroke:#333,stroke-width:2px;
    style E fill:#fff,stroke:#333,stroke-width:2px;
    style F fill:#fff,stroke:#333,stroke-width:2px;
    style G fill:#fff,stroke:#333,stroke-width:2px;
    style H fill:#fff,stroke:#333,stroke-width:2px;
    style I fill:#fff,stroke:#333,stroke-width:2px;
```
Title: High-Level Data Pipeline Flow
Sources:
- [configs/data/cityscapes.yaml]()
- [sparserefine/datasets/__init__.py]()

### Code Entity Map: Data Loading
```mermaid
graph TD
    subgraph "Configuration Space"
        ConfigData[configs/data/cityscapes.yaml]
    end

    subgraph "Code Entity Space"
        CityscapesDataset["sparserefine.datasets.Cityscapes"]
        DataLoader["torch.utils.data.DataLoader"]
    end

    ConfigData -- "_target_: sparserefine.datasets.Cityscapes" --> CityscapesDataset;
    ConfigData -- "_target_: torch.utils.data.DataLoader" --> DataLoader;
    CityscapesDataset -- "Instantiated by" --> DataLoader;
    DataLoader -- "Used by" --> LightningDataModule;
```
Title: Configuration to Code Entity Mapping for Data Loading
Sources:
- [configs/data/cityscapes.yaml:7-11, 17-21]()
- [sparserefine/datasets/__init__.py:1]()

---

