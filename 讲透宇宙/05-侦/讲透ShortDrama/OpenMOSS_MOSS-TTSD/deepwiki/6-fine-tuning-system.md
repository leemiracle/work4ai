<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTSD · page 6 Fine-tuning System · fetched 2026-11-12 -->

# Fine-tuning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- legacy/v0.7/README.md
- legacy/v0.7/finetune/finetune_workflow.py

</details>



## Purpose and Scope

The Fine-tuning System provides comprehensive functionality for customizing and adapting the MOSS-TTSD model to specific voices, datasets, and use cases. This system supports both full parameter fine-tuning and parameter-efficient LoRA (Low-Rank Adaptation) fine-tuning methods. The system handles the complete training pipeline from data loading through model checkpointing and final model export.

For information about data preprocessing and preparation, see [Data Preprocessing](#6.1). For details about the core model architecture being fine-tuned, see [MossTTSDelay Model](#4).

## Fine-tuning System Architecture

The fine-tuning system is built around the HuggingFace Transformers training framework with custom components for handling the multi-channel audio token sequences used by MOSS-TTSD.

```mermaid
graph TB
    subgraph "Configuration Layer"
        TrainingConfig["training_config.yaml<br/>Training Parameters"]
        LoRAConfig["lora_config.yaml<br/>LoRA Parameters"] 
        WorkflowConfig["finetune_config.yaml<br/>Workflow Settings"]
    end
    
    subgraph "Data Processing"
        PickleData["*.pkl Files<br/>Preprocessed Training Data"]
        MetasData["*_metas.npy<br/>Data Index Arrays"]
        LazySupervisedDataset["LazySupervisedDataset<br/>Dataset Loader"]
        DataCollatorForSupervisedDataset["DataCollatorForSupervisedDataset<br/>Batch Collator"]
    end
    
    subgraph "Model Components"
        BaseModel["AsteroidTTSInstruct<br/>fnlp/MOSS-TTSD-v0.5"]
        LoRAModel["PEFT LoRA Model<br/>get_peft_model()"]
        AutoTokenizer["AutoTokenizer<br/>Text Processing"]
    end
    
    subgraph "Training Framework"
        Trainer["HF Transformers Trainer<br/>Training Loop"]
        TrainingArguments["TrainingArguments<br/>Training Configuration"]
        GradientCheckpointing["Gradient Checkpointing<br/>Memory Optimization"]
    end
    
    subgraph "Output"
        CheckpointDir["Checkpoint Directory<br/>Intermediate Saves"]
        FinalModel["Fine-tuned Model<br/>Complete or Merged"]
        TensorBoard["TensorBoard Logs<br/>Training Metrics"]
    end
    
    TrainingConfig --> TrainingArguments
    LoRAConfig --> LoRAModel
    WorkflowConfig --> BaseModel
    
    PickleData --> LazySupervisedDataset
    MetasData --> LazySupervisedDataset
    LazySupervisedDataset --> DataCollatorForSupervisedDataset
    
    BaseModel --> LoRAModel
    BaseModel --> Trainer
    LoRAModel --> Trainer
    AutoTokenizer --> DataCollatorForSupervisedDataset
    
    TrainingArguments --> Trainer
    DataCollatorForSupervisedDataset --> Trainer
    GradientCheckpointing --> BaseModel
    GradientCheckpointing --> LoRAModel
    
    Trainer --> CheckpointDir
    Trainer --> TensorBoard
    LoRAModel --> FinalModel
    BaseModel --> FinalModel
```

Sources: [legacy/v0.7/finetune/finetune.py:1-299](), [legacy/v0.7/finetune/finetune_workflow.py:1-113]()

## Fine-tuning Workflow Process

The complete fine-tuning process involves data preparation, model initialization, training execution, and model export. The `finetune_workflow.py` script automates these steps.

```mermaid
flowchart TD
    subgraph "Workflow Entry Points"
        DirectFT["finetune.py<br/>Direct Fine-tuning"]
        WorkflowFT["finetune_workflow.py<br/>Complete Workflow"]
    end
    
    subgraph "Configuration Loading"
        LoadYAML["yaml.safe_load()<br/>Config Parsing"]
        ValidateConfig["Configuration Validation<br/>Path Checks"]
    end
    
    subgraph "Data Pipeline" 
        DataPreprocess["data_preprocess.process_data()<br/>JSONL to PKL Conversion"]
        LoadDataset["LazySupervisedDataset.__init__()<br/>Load Training Data"]
        DataCollation["DataCollatorForSupervisedDataset<br/>Batch Processing"]
    end
    
    subgraph "Model Initialization"
        LoadModel["AsteroidTTSInstruct.from_pretrained()<br/>Load Base Model"]
        ConfigureWeights["model.set_weights([8,2,1,1,1,1,1,1])<br/>Channel Weight Setup"]
        LoRASetup["get_peft_model(model, lora_config)<br/>LoRA Wrapper"]
        GradCheckpoint["model.gradient_checkpointing_enable()<br/>Memory Optimization"]
    end
    
    subgraph "Training Execution"
        CreateTrainer["Trainer(model, args, data_collator)<br/>HF Trainer Setup"]
        TrainLoop["trainer.train()<br/>Training Loop"]
        Checkpointing["save_steps Checkpoints<br/>Periodic Model Saves"]
    end
    
    subgraph "Model Export"
        LoRAMerge["model.merge_and_unload()<br/>Merge LoRA Weights"]
        SaveModel["model.save_pretrained()<br/>Export Final Model"]
        SaveTokenizer["tokenizer.save_pretrained()<br/>Export Tokenizer"]
    end
    
    WorkflowFT --> LoadYAML
    DirectFT --> LoadYAML
    LoadYAML --> ValidateConfig
    ValidateConfig --> DataPreprocess
    DataPreprocess --> LoadDataset
    LoadDataset --> DataCollation
    
    ValidateConfig --> LoadModel
    LoadModel --> ConfigureWeights
    ConfigureWeights --> LoRASetup
    ConfigureWeights --> GradCheckpoint
    LoRASetup --> GradCheckpoint
    
    DataCollation --> CreateTrainer
    GradCheckpoint --> CreateTrainer
    CreateTrainer --> TrainLoop
    TrainLoop --> Checkpointing
    
    TrainLoop --> LoRAMerge
    TrainLoop --> SaveModel
    LoRAMerge --> SaveModel
    SaveModel --> SaveTokenizer
```

For details on the automated execution, see [Workflow Automation](#6.4).

Sources: [legacy/v0.7/finetune/finetune_workflow.py:14-112](), [legacy/v0.7/finetune/finetune.py:118-248]()

## Core Training Components

### LazySupervisedDataset

The `LazySupervisedDataset` class handles efficient loading of preprocessed training data from pickle files with memory optimization. It uses byte offset pointers from `*_metas.npy` files to load samples on-demand, which is critical for large-scale training.

For implementation details, see [Training Implementation](#6.2).

Sources: [legacy/v0.7/finetune/finetune.py:24-76]()

### DataCollatorForSupervisedDataset

The `DataCollatorForSupervisedDataset` handles batching and padding of variable-length sequences with multi-channel support. It ensures proper padding structure where channel 0 uses `pad_token_id` and other channels use a `filler_token_id` (defaulting to 1024).

Sources: [legacy/v0.7/finetune/finetune.py:78-116]()

## Training Modes

### Full Parameter Fine-tuning

Full fine-tuning trains all parameters of the `AsteroidTTSInstruct` model. This mode is memory-intensive and typically requires gradient checkpointing and multi-GPU setups via `torchrun`.

For configuration and multi-GPU setup, see [Training Implementation](#6.2).

Sources: [legacy/v0.7/finetune/finetune.py:124-144](), [legacy/v0.7/finetune/finetune.py:199-220]()

### LoRA Fine-tuning

LoRA (Low-Rank Adaptation) provides parameter-efficient fine-tuning by only training low-rank decomposition matrices. This significantly reduces VRAM requirements and allows for training on consumer-grade hardware. The system supports rank-stabilized LoRA (`use_rslora`) and target modules across the attention and MLP layers.

For adapter configuration and merging, see [LoRA Fine-tuning](#6.3).

Sources: [legacy/v0.7/finetune/finetune.py:146-192](), [legacy/v0.7/finetune/finetune.py:234-242]()

## Sub-pages

- [Data Preprocessing](#6.1) — Converting JSONL datasets to memory-mapped PKL format.
- [Training Implementation](#6.2) — Details on the training loop, datasets, and multi-GPU setup.
- [LoRA Fine-tuning](#6.3) — Configuration and management of parameter-efficient adapters.
- [Workflow Automation](#6.4) — End-to-end automation with `finetune_workflow.py`.

---

