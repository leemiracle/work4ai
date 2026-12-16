<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/offsite-tuning · page 4 Datasets · fetched 2026-11-22 -->

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [dataset/make_all.sh](dataset/make_all.sh)

</details>



This page provides an overview of the datasets used in Offsite-Tuning and how they are prepared for model training. The repository includes several scripts to prepare vision datasets that serve as downstream tasks for evaluating and demonstrating the effectiveness of the Offsite-Tuning approach.

For information about how datasets are processed during training, see [Data Pipeline](#2.1).

## Dataset Preparation System

The Offsite-Tuning repository includes a collection of Python scripts in the `dataset/` directory that prepare various vision datasets for downstream tasks. These scripts handle downloading, extracting, and formatting the datasets for use in training and evaluation.

```mermaid
flowchart TD
    subgraph "Dataset Preparation System"
        MakeAll["make_all.sh<br>Master script"]
        Food["make_food.py<br>Food-101"]
        Flowers["make_flowers102.py<br>Flowers102"]
        Cars["make_stanford_cars.py<br>Stanford Cars"]
        Pets["make_pets.py<br>Oxford-IIIT Pets"]
        
        MakeAll --> Food
        MakeAll --> Flowers
        MakeAll --> Cars
        MakeAll --> Pets
        
        Food & Flowers & Cars & Pets --> PreparedData["Prepared Vision Datasets"]
    end
    
    PreparedData --> |"Used for downstream tasks"| OffsiteTuning["Offsite-Tuning System"]
```

Sources: [dataset/make_all.sh]()

The `make_all.sh` script provides a simple way to run all dataset preparation scripts in sequence:

```bash
#!/usr/bin/env bash
python make_food.py
python make_flowers102.py
python make_stanford_cars.py
python make_pets.py
```

## Vision Datasets

The Offsite-Tuning repository includes scripts to prepare four popular vision datasets for downstream classification tasks:

| Dataset | Script | Classes | Typical Usage | 
|---------|--------|---------|---------------|
| Food-101 | `make_food.py` | 101 food categories | Food image classification |
| Flowers102 | `make_flowers102.py` | 102 flower categories | Fine-grained flower classification |
| Stanford Cars | `make_stanford_cars.py` | 196 car models | Fine-grained car classification |
| Oxford-IIIT Pets | `make_pets.py` | 37 pet categories | Pet breed classification |

Sources: [dataset/make_all.sh](), [README.md:35-38]()

These datasets represent a diverse range of vision classification tasks, with varying numbers of classes and difficulty levels, making them suitable for evaluating the Offsite-Tuning approach across different domains.

## Role in Offsite-Tuning Workflow

In the context of Offsite-Tuning, these datasets play a crucial role as the downstream data owned by the data owner. They are used to fine-tune the adapter provided by the model owner, with the emulator's assistance.

```mermaid
flowchart LR
    subgraph "ModelOwner"
        FM["Foundation Model"]
        FM --> |"Extract"| A["Lightweight Adapter"]
        FM --> |"Create"| E["Lossy Compressed Emulator"]
    end
    
    subgraph "DataOwner"
        DS["Vision Datasets<br>(Food-101, Flowers102, etc.)"]
        A --> |"Transfer"| A2["Adapter"]
        E --> |"Transfer"| E2["Emulator"]
        
        DS & A2 & E2 --> FT["Fine-tuning Process"]
        FT --> FA["Fine-tuned Adapter"]
    end
    
    FA --> |"Return"| ModelOwner
    
    subgraph "Fine-tuning Data Flow"
        direction TB
        RawData["Raw Dataset"] --> ProcessedData["Processed Dataset"]
        ProcessedData --> BatchData["Training Batches"]
        BatchData --> ModelTraining["Model Training"]
    end
```

Sources: [README.md:7-15]()

## Dataset Processing Integration

The prepared datasets from the `dataset/` directory are integrated with the Offsite-Tuning system through the data pipeline. This pipeline handles loading, tokenizing, and formatting the datasets for language model training.

```mermaid
flowchart TD
    subgraph "Dataset Preparation"
        VisionScripts["Vision Dataset Scripts<br>(make_food.py, etc.)"]
        VisionData["Prepared Vision Datasets"]
        
        VisionScripts --> VisionData
    end
    
    subgraph "Data Pipeline Integration"
        RawDS["get_raw_datasets()"]
        TokenDS["get_tokenized_datasets()"]
        LMDS["get_lm_datasets()"]
        
        VisionData --> RawDS
        RawDS --> TokenDS
        TokenDS --> LMDS
        LMDS --> Training["Model Training<br>(run_clm.py)"]
    end
```

Sources: [README.md:34-38]()

## Key Features of Dataset System

The dataset preparation system in Offsite-Tuning has several important characteristics:

1. **Standardization**: All datasets are processed into a consistent format that can be used by the Offsite-Tuning training pipeline
2. **Modularity**: Each dataset has its own preparation script, allowing for easy addition of new datasets
3. **Convenience**: The `make_all.sh` script provides a simple way to prepare all datasets at once
4. **Privacy Simulation**: These datasets simulate the real-world scenario where data owners have private data that they do not want to share with model owners

## Example Use Case

In a typical Offsite-Tuning workflow, the datasets are used as follows:

1. The data owner prepares one or more vision datasets using the scripts in the `dataset/` directory
2. The model owner provides a lightweight adapter and lossy compressed emulator
3. The data owner fine-tunes the adapter on their prepared dataset with the emulator's assistance
4. The fine-tuned adapter is returned to the model owner, who plugs it into the full model

This workflow preserves both data privacy (the model owner never sees the datasets) and model privacy (the data owner never sees the full model), while achieving comparable performance to full model fine-tuning.

---

