<!-- source: DeepWiki mcp.deepwiki.com · repo prateeky2806/ties-merging · page 5 Data Pipeline · fetched 2026-11-28 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/data/Batcher.py](src/data/Batcher.py)
- [src/data/PytorchDataset.py](src/data/PytorchDataset.py)
- [src/data/dataset_mixtures.py](src/data/dataset_mixtures.py)
- [src/data/dataset_readers.py](src/data/dataset_readers.py)

</details>



The data pipeline handles the complete flow of data from raw datasets to model-ready batches. It provides a flexible architecture for loading diverse datasets, applying templates for prompt-based learning, and preparing batched tensors for training and evaluation. The pipeline supports both individual datasets and dataset mixtures, with built-in caching and distributed training capabilities.

For information about how these data batches are consumed during training, see [Training System](#4.1). For details on evaluation data processing, see [Evaluation System](#4.3).

## Data Flow Architecture

The data pipeline follows a four-stage architecture: dataset loading, template application, tokenization, and batching.

```mermaid
graph TD
    subgraph "Raw Data Sources"
        HF["Hugging Face Datasets<br/>load_dataset()"]
        SC["Story Cloze<br/>Local Dataset"]
        FS["Few-shot Datasets<br/>JSONL Files"]
    end
    
    subgraph "Dataset Reading Layer"
        DR["DatasetReader Classes<br/>RTEReader, COPAReader, etc."]
        DMR["DatasetMixtureReader<br/>dataset_mixtures.py"]
    end
    
    subgraph "Template Processing"
        PT["PromptSource Templates<br/>DatasetTemplates"]
        TA["Template Application<br/>_applyTemplate_toData()"]
    end
    
    subgraph "Tokenization Layer"
        PD["PytorchDataset<br/>__getitem__()"]
        TK["Tokenizer<br/>Hugging Face Tokenizer"]
    end
    
    subgraph "Batch Preparation"
        BT["Batcher<br/>get_trainBatches()"]
        DL["DataLoader<br/>PyTorch DataLoader"]
        DS["DistributedSampler<br/>Multi-GPU Support"]
    end
    
    subgraph "Model Consumption"
        MB["Model Batches<br/>Tokenized Tensors"]
    end
    
    HF --> DR
    SC --> DR
    FS --> DR
    DR --> DMR
    DMR --> TA
    PT --> TA
    TA --> PD
    PD --> TK
    TK --> BT
    BT --> DL
    BT --> DS
    DL --> MB
    DS --> MB
```

Sources: [src/data/dataset_readers.py:1-1048](), [src/data/dataset_mixtures.py:1-188](), [src/data/PytorchDataset.py:1-129](), [src/data/Batcher.py:1-136]()

## Dataset Reader System

The dataset reader system provides a unified interface for loading and preprocessing various NLP datasets. Each dataset has a specialized reader class that inherits from the base `DatasetReader`.

### Dataset Reader Hierarchy

```mermaid
graph TD
    subgraph "Base Reader"
        DR["DatasetReader<br/>Base Class"]
    end
    
    subgraph "SuperGLUE Datasets"
        RTE["RTEReader<br/>rte"]
        COPA["COPAReader<br/>copa"]
        CB["CBReader<br/>cb"]
        WiC["WiCReader<br/>wic"]
        WSC["WSCReader<br/>wsc"]
    end
    
    subgraph "Common Sense Reasoning"
        WG["WinograndeReader<br/>winogrande"]
        HS["HSwagReader<br/>h-swag"]
        SC["StoryClozeReader<br/>story_cloze"]
    end
    
    subgraph "Question Answering"
        CQ["CosmosQAReader<br/>cosmos_qa"]
        SI["SocialIQAReader<br/>social_iqa"]
        QA["QuAILReader<br/>quail"]
        WQ["WikiQAReader<br/>wiki_qa"]
        QZ["QuaRTzReader<br/>quartz"]
        QS["QASCReader<br/>qasc"]
        RP["ROPESReader<br/>ropes"]
    end
    
    subgraph "Natural Language Inference"
        A1["ANLIR1Reader<br/>anli-r1"]
        A2["ANLIR2Reader<br/>anli-r2"]
        A3["ANLIR3Reader<br/>anli-r3"]
        PS["PAWSReader<br/>paws"]
    end
    
    DR --> RTE
    DR --> COPA
    DR --> CB
    DR --> WiC
    DR --> WSC
    DR --> WG
    DR --> HS
    DR --> SC
    DR --> CQ
    DR --> SI
    DR --> QA
    DR --> WQ
    DR --> QZ
    DR --> QS
    DR --> RP
    DR --> A1
    DR --> A2
    DR --> A3
    DR --> PS
```

Sources: [src/data/dataset_readers.py:15-295](), [src/data/dataset_readers.py:1023-1048]()

### Core DatasetReader Functionality

The `DatasetReader` class provides several key methods for data processing:

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `_get_origData()` | Load raw dataset from source | `split` (train/validation/test) |
| `_get_datasetTemplates()` | Filter templates by metrics | `templateNames_toIgnore`, `metrics_toUse` |
| `_applyTemplate_toData()` | Apply templates to create inputs | `template_idx`, `is_evaluation` |
| `get_dataset()` | Main interface for processed data | `split`, `template_idx`, `is_evaluation` |

The system supports multiple template strategies controlled by `template_idx`:
- `>= 0`: Fixed template across dataset
- `-1`: Rotating templates per datapoint
- `-2`: Cross product of templates and datapoints  
- `-3`: Random template per datapoint

Sources: [src/data/dataset_readers.py:226-294](), [src/data/dataset_readers.py:152-207]()

## Dataset Mixture System

Dataset mixtures allow combining multiple datasets for multi-task training. The system defines predefined mixtures and supports custom combinations.

### Predefined Mixtures

```mermaid
graph LR
    subgraph "Dataset Mixtures"
        EQ["eight_qa<br/>8 QA Datasets"]
        T0["T0_held_out<br/>11 Held-out Datasets"]
        T5["t5_mixture<br/>7 Core Datasets"]
    end
    
    subgraph "Eight QA Datasets"
        EQ --> CQ2["cosmos_qa"]
        EQ --> SI2["social_iqa"]
        EQ --> PS2["paws"]
        EQ --> QA2["quail"]
        EQ --> WQ2["wiki_qa"]
        EQ --> QZ2["quartz"]
        EQ --> QS2["qasc"]
        EQ --> RP2["ropes"]
    end
    
    subgraph "T5 Mixture"
        T5 --> PS3["paws"]
        T5 --> QS3["qasc"]
        T5 --> QZ3["quartz"]
        T5 --> SC3["story_cloze"]
        T5 --> WQ3["wiki_qa"]
        T5 --> WG3["winogrande"]
        T5 --> WSC3["wsc"]
    end
```

The `DatasetMixtureReader` handles sampling and combining datasets with configurable limits per dataset.

Sources: [src/data/dataset_mixtures.py:8-42](), [src/data/dataset_mixtures.py:44-129]()

### Mixture Processing Logic

The mixture reader implements sophisticated sampling strategies:

| Template Strategy | Behavior | Implementation |
|------------------|----------|----------------|
| Single Template (`>= -1`) | Same template across mixture | Direct concatenation |
| Cross Product (`-2`) | All templates per dataset | Equal samples per template |
| Random Template (`-3`) | Random per datapoint | Template selection in reader |

Sources: [src/data/dataset_mixtures.py:52-122]()

## Tokenization and Dataset Preparation

The `PytorchDataset` class handles the conversion from text to model-ready tensors.

### PytorchDataset Processing

```mermaid
graph TD
    subgraph "Input Processing"
        DP["Datapoint<br/>Raw Text"]
        TK["Tokenizer<br/>tokenizer()"]
        IT["Input Tokens<br/>input_ids + attention_mask"]
    end
    
    subgraph "Choice Handling"
        AC["Answer Choices<br/>Multiple Choice Tasks"]
        CT["Choice Tokens<br/>all_choices_ids"]
        TG["Target Text<br/>Generation Tasks"]
        TT["Target Tokens<br/>target_ids"]
    end
    
    subgraph "Batch Collation"
        BC["collate_fn()<br/>Padding Logic"]
        PS["Pad Sequences<br/>pad_sequence()"]
        BT["Batch Tensors<br/>Device Transfer"]
    end
    
    DP --> TK
    TK --> IT
    DP --> AC
    DP --> TG
    AC --> CT
    TG --> TT
    IT --> BC
    CT --> BC
    TT --> BC
    BC --> PS
    PS --> BT
```

The tokenization process handles two data formats:
- **Multiple Choice**: Tasks with `answer_choices` (e.g., COPA, RTE)
- **Generation**: Tasks with `target` text (e.g., ROPES)

Sources: [src/data/PytorchDataset.py:18-70](), [src/data/PytorchDataset.py:72-128]()

### Collation and Padding

The `collate_fn` method implements intelligent padding:

```python
# Key padding logic from PytorchDataset.collate_fn
if ("ids" in k) or ("mask" in k):
    if "ids" in k:
        padToken_id = self.tokenizer.pad_token_id or self.tokenizer.eos_token_id
    elif "mask" in k:
        padToken_id = 0
    
    datapoint_batched[k] = torch.nn.utils.rnn.pad_sequence(
        batch_ofValues, batch_first=True, padding_value=padToken_id
    )
```

Sources: [src/data/PytorchDataset.py:102-121]()

## Batch Generation System

The `Batcher` class coordinates data loading with support for distributed training and different batch sizes for training vs evaluation.

### Batcher Architecture

```mermaid
graph TD
    subgraph "Batcher Initialization"
        BR["Batcher.__init__()<br/>Configuration"]
        DR2["dataset_reader"]
        PDF["createPytorchDataset_fn"]
        BS["Batch Sizes<br/>train_batchSize, eval_batchSize"]
    end
    
    subgraph "Data Loader Creation"
        DLC["create_data_loader()<br/>PyTorch Integration"]
        DS2["DistributedSampler<br/>Multi-GPU Support"]
        DL2["DataLoader<br/>Batch Generation"]
    end
    
    subgraph "Batch Generators"
        TB["get_trainBatches()<br/>Infinite Generator"]
        EB["get_evalBatches()<br/>Single Pass"]
        SB["get_splitOfBatches()<br/>Generic Split"]
    end
    
    subgraph "Distributed Training"
        WS["world_size > 1"]
        EP["Epoch Management<br/>sampler.set_epoch()"]
        RK["Rank Assignment<br/>device"]
    end
    
    BR --> DR2
    BR --> PDF
    BR --> BS
    DR2 --> DLC
    DLC --> DS2
    DLC --> DL2
    DL2 --> TB
    DL2 --> EB
    DL2 --> SB
    WS --> DS2
    DS2 --> EP
    DS2 --> RK
```

Sources: [src/data/Batcher.py:12-45](), [src/data/Batcher.py:50-78]()

### Training vs Evaluation Data Loading

| Method | Use Case | Shuffle | Infinite | Batch Size |
|--------|----------|---------|----------|------------|
| `get_trainBatches()` | Model training | Yes | Yes | `train_batchSize` |
| `get_evalBatches()` | Model evaluation | No | No | `eval_batchSize` |
| `get_splitOfBatches()` | Generic splits | No | No | `eval_batchSize` |

The training batch generator implements infinite iteration with epoch tracking for distributed training:

```python
# Training batch generator with epoch management
while True:
    if is_distributedSetup(self.world_size):
        sampler.set_epoch(self.current_epoch)
    
    for x in data_loader:
        yield x
    
    self.current_epoch += 1
```

Sources: [src/data/Batcher.py:80-97](), [src/data/Batcher.py:118-135]()

## Template System Integration

The data pipeline integrates with PromptSource templates to convert raw examples into formatted inputs for prompt-based learning.

### Template Application Process

```mermaid
graph LR
    subgraph "Template Selection"
        TI["template_idx<br/>Strategy Parameter"]
        AT["all_templates<br/>Filtered Templates"]
        TS["Template Selection<br/>Fixed/Rotating/Random"]
    end
    
    subgraph "Template Application"
        TA2["template.apply()<br/>Generate Input/Target"]
        AC2["template.get_answer_choices_list()<br/>For Evaluation"]
        IT2["Input Text<br/>Formatted Prompt"]
        TT2["Target Text<br/>Expected Output"]
    end
    
    subgraph "Data Preparation"
        NDP["new_datapoint<br/>Enhanced Datapoint"]
        IE["is_evaluation<br/>Mode Flag"]
        FC["Final Conversion<br/>Ready for Tokenization"]
    end
    
    TI --> TS
    AT --> TS
    TS --> TA2
    TA2 --> IT2
    TA2 --> TT2
    IE --> AC2
    AC2 --> NDP
    IT2 --> NDP
    TT2 --> NDP
    NDP --> FC
```

Sources: [src/data/dataset_readers.py:152-207](), [src/data/dataset_readers.py:117-150]()

## Error Handling and Validation

The data pipeline includes comprehensive validation and error handling:

### Split Validation
- Validates split names against allowed values: `["validation", "validation_full", "train", "test"]`
- Handles dataset-specific split mappings (e.g., Story Cloze test→validation)

### Data Integrity Checks
- Ensures sufficient validation samples for train/test splits
- Validates template compatibility with dataset metrics
- Handles missing tokenizer pad tokens gracefully

### Caching Strategy
- Dataset readers cache original data by split: `self.cached_origData`
- Processed datasets cached by `(split, template_idx)` pairs: `self.cached_datasets`
- Mixture readers implement similar caching for combined datasets

Sources: [src/data/dataset_readers.py:100-105](), [src/data/dataset_readers.py:246-286](), [src/data/Batcher.py:100-105]()

---

