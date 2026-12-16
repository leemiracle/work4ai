<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/ERNIE · page 4 Training and Fine-tuning · fetched 2026-11-19 -->

# Training and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code/run_tacred.py](code/run_tacred.py)

</details>



This document covers the training and fine-tuning processes for ERNIE models, including pre-training from scratch and adapting pre-trained models for downstream tasks. The training system supports both knowledge-enhanced pre-training and task-specific fine-tuning across multiple domains including relation classification and entity typing.

For detailed pre-training procedures, see [Pre-training](#4.1). For task-specific fine-tuning guides, see [Relation Classification](#4.2) and [Entity Typing](#4.3).

## Training Overview

The ERNIE training system consists of two main phases: pre-training on Wikipedia data with knowledge graph integration, and fine-tuning on downstream tasks. The system uses a unified architecture based on knowledge-enhanced BERT models that can be adapted for various natural language understanding tasks.

### Training Process Flow

```mermaid
graph TD
    A[pretrain_data] --> B["run_pretrain.py"]
    B --> C["ERNIE Base Model"]
    
    D[task_datasets] --> E["Task-specific Scripts"]
    C --> E
    
    E --> F["run_tacred.py"]
    E --> G["run_fewrel.py"] 
    E --> H["run_typing.py"]
    
    I["kg_embed/entity2vec.vec"] --> B
    I --> F
    I --> G
    I --> H
    
    J["kg_embed/entity2id.txt"] --> B
    J --> F
    J --> G
    J --> H
    
    F --> K["TACRED Fine-tuned Model"]
    G --> L["FewRel Fine-tuned Model"]
    H --> M["Entity Typing Fine-tuned Model"]
    
    N["BertForPreTraining"] --> B
    O["BertForSequenceClassification"] --> F
    O --> G
    P["BertForEntityTyping"] --> H
```

Sources: [README.md:72-76](), [README.md:106-136](), [code/run_tacred.py:444-446]()

## Core Training Components

The training system is built around several key components that handle model architecture, optimization, and data processing with entity integration.

### Model Architecture Components

| Component | Purpose | Used In |
|-----------|---------|---------|
| `BertForPreTraining` | Handles MLM, NSP, and entity prediction | Pre-training |
| `BertForSequenceClassification` | Sequence classification tasks | Relation classification |
| `BertForEntityTyping` | Entity type classification | Entity typing tasks |
| `BertTokenizer` | Entity-aware tokenization | All training scripts |
| `BertAdam` | BERT-specific optimizer | All training scripts |

### Entity Integration Components

```mermaid
graph LR
    A["kg_embed/entity2id.txt"] --> B["Entity ID Mapping"]
    C["kg_embed/entity2vec.vec"] --> D["Entity Embeddings"]
    
    B --> E["convert_examples_to_features()"]
    D --> F["torch.nn.Embedding.from_pretrained()"]
    
    E --> G["input_ent"]
    E --> H["ent_mask"]
    F --> I["Entity Embedding Layer"]
    
    G --> I
    H --> I
    I --> J["ERNIE Model Forward Pass"]
```

Sources: [code/run_tacred.py:140-145](), [code/run_tacred.py:504-514](), [code/run_tacred.py:541-542]()

## Training Workflow Architecture

The training workflow follows a consistent pattern across all tasks, with specific adaptations for different downstream applications.

### Common Training Pipeline

```mermaid
graph TD
    A["Raw Data"] --> B["DataProcessor"]
    B --> C["InputExample"]
    C --> D["convert_examples_to_features()"]
    
    E["BertTokenizer"] --> D
    F["entity2id.txt"] --> D
    D --> G["InputFeatures"]
    
    G --> H["TensorDataset"]
    H --> I["DataLoader"]
    
    J["entity2vec.vec"] --> K["torch.nn.Embedding"]
    K --> L["Entity Embedding Layer"]
    
    M["BertModel"] --> N["Task-specific Head"]
    L --> M
    I --> O["Training Loop"]
    N --> O
    
    P["BertAdam"] --> O
    O --> Q["Model Checkpoints"]
```

Sources: [code/run_tacred.py:134-282](), [code/run_tacred.py:519-530](), [code/run_tacred.py:535-567]()

### Training Configuration

The training system supports extensive configuration through command-line arguments that control model behavior, optimization parameters, and hardware utilization.

| Parameter Category | Key Parameters | Purpose |
|-------------------|----------------|---------|
| Model Configuration | `--ernie_model`, `--max_seq_length` | Model selection and input constraints |
| Training Control | `--num_train_epochs`, `--train_batch_size`, `--learning_rate` | Training dynamics |
| Optimization | `--fp16`, `--gradient_accumulation_steps`, `--warmup_proportion` | Performance and stability |
| Entity Processing | `--threshold` | Entity confidence filtering |
| Hardware | `--local_rank`, `--no_cuda` | Distributed and GPU settings |

Sources: [README.md:109-136](), [code/run_tacred.py:315-391]()

## Fine-tuning Process Architecture

Fine-tuning adapts the pre-trained ERNIE model for specific downstream tasks through task-specific model heads and training procedures.

### Task-Specific Model Heads

```mermaid
graph TB
    A["ERNIE Base Model"] --> B["BertPooler"]
    B --> C["Task-specific Classification Head"]
    
    C --> D["Relation Classification<br/>BertForSequenceClassification"]
    C --> E["Entity Typing<br/>BertForEntityTyping"]
    
    F["Entity Embeddings<br/>entity2vec.vec"] --> A
    G["Entity Masks<br/>ent_mask"] --> A
    H["Input Entities<br/>input_ent"] --> A
    
    I["Cross-entropy Loss"] --> D
    I --> E
    
    J["BertAdam Optimizer"] --> K["Parameter Updates"]
    K --> A
    K --> C
```

Sources: [code/run_tacred.py:444-446](), [code/run_tacred.py:461-492]()

### Fine-tuning Data Processing

The fine-tuning process requires specialized data processing to handle entity annotations and task-specific input formats.

```mermaid
graph LR
    A["Task Dataset"] --> B["Task DataProcessor"]
    B --> C["Entity Annotation<br/>TAGME Integration"]
    
    C --> D["Entity Position Extraction"]
    D --> E["Entity Marking<br/># entity # $ entity $"]
    
    E --> F["BertTokenizer.tokenize()"]
    F --> G["Token Sequences"]
    F --> H["Entity Sequences"]
    
    I["Confidence Threshold<br/>--threshold"] --> J["Entity Filtering"]
    H --> J
    J --> K["Filtered Entity Features"]
    
    G --> L["InputFeatures"]
    K --> L
    L --> M["Training Batch"]
```

Sources: [code/run_tacred.py:134-282](), [code/run_tacred.py:157-175](), [code/run_tacred.py:162-174]()

## Training Execution and Monitoring

The training system provides comprehensive monitoring and checkpointing capabilities for managing long-running training processes.

### Training Loop Implementation

The core training loop handles mixed precision training, gradient accumulation, and learning rate scheduling with entity-aware forward passes.

Key training components:
- **Entity Embedding Integration**: `embed(input_ent+1).to(device)` at [code/run_tacred.py:541]()
- **Mixed Precision Support**: Conditional `.half()` conversion for entity embeddings at [code/run_tacred.py:542]()
- **Gradient Accumulation**: Configurable accumulation steps at [code/run_tacred.py:545-546]()
- **Learning Rate Scheduling**: Warmup linear scheduling at [code/run_tacred.py:559-561]()
- **Model Checkpointing**: Per-epoch model saving at [code/run_tacred.py:566-567]()

### Hardware Optimization

The training system supports distributed training and mixed precision optimization:

- **Distributed Training**: Multi-GPU support with `DistributedDataParallel` at [code/run_tacred.py:451-456]()
- **Mixed Precision**: FP16 training with APEX integration at [code/run_tacred.py:447-448](), [code/run_tacred.py:472-486]()
- **Memory Efficiency**: Entity embedding loading and management at [code/run_tacred.py:502-514]()

Sources: [code/run_tacred.py:535-572](), [code/run_tacred.py:447-458](), [code/run_tacred.py:472-492]()

---

