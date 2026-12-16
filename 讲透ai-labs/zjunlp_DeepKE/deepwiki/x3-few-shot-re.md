<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/DeepKE · extra page Few-Shot RE · fetched 2026-11-19 -->

# Few-Shot RE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/re/few-shot/README.md](example/re/few-shot/README.md)
- [example/re/few-shot/README_CN.md](example/re/few-shot/README_CN.md)
- [example/re/few-shot/conf/config.yaml](example/re/few-shot/conf/config.yaml)
- [example/re/few-shot/conf/hydra/output/custom.yaml](example/re/few-shot/conf/hydra/output/custom.yaml)
- [example/re/few-shot/conf/train.yaml](example/re/few-shot/conf/train.yaml)
- [example/re/few-shot/predict.py](example/re/few-shot/predict.py)
- [example/re/few-shot/run.py](example/re/few-shot/run.py)

</details>



## Purpose and Scope

This document provides detailed information about the Few-Shot Relation Extraction (RE) module in DeepKE. Few-Shot RE addresses the challenge of extracting relations between entities when only limited labeled data is available. It implements the KnowPrompt methodology, which leverages prompt-tuning with knowledge integration for effective relation extraction in low-resource scenarios.

For information about standard supervised relation extraction, see [Standard RE](#5.2.1). For document-level relation extraction, see [Document-level RE](#5.2.3).

Sources: [example/re/few-shot/README.md:16-22]()

## Model Architecture

Few-Shot RE in DeepKE is based on the KnowPrompt approach, introduced in the paper "KnowPrompt: Knowledge-aware Prompt-tuning with Synergistic Optimization for Relation Extraction" (WWW 2022). The model utilizes a pre-trained language model (typically BERT) combined with prompt-based tuning to improve relation extraction in scenarios with limited labeled data.

### KnowPrompt Model

```mermaid
flowchart TD
    subgraph "KnowPrompt Architecture"
        PT["Pre-trained Language Model<br>(BERT)"]
        
        subgraph "Knowledge-aware Prompting"
            EP["Entity Prompt<br>(ptune_k tokens)"]
            RP["Relation Prompt<br>(label words)"]
            MT["Marker Tokens<br>[E1], [/E1], [E2], [/E2]"]
        end
        
        subgraph "Synergistic Optimization"
            TO["Template Optimizer"]
            LO["Label Word Optimizer"]
        end
        
        Input["Input Text"] --> MT
        MT --> EP
        EP & RP --> PT
        PT --> LO
        PT --> TO
        LO & TO --> Output["Relation Prediction"]
    end
```

The KnowPrompt architecture enhances prompt-tuning with relation-specific knowledge by:

1. **Entity Markers**: Using special tokens (`[E1]`, `[/E1]`, `[E2]`, `[/E2]`) to highlight subject and object entities in the text
2. **Entity Prompts**: Introducing learnable prompt tokens (`ptune_k` parameter in configuration) around entity mentions
3. **Relation Prompts**: Using label words (verbalizations) that represent relations semantically
4. **Synergistic Optimization**: Jointly optimizing the template and label word selection

Sources: [example/re/few-shot/README.md:16-22](), [example/re/few-shot/conf/train.yaml:60]()

## Implementation Details

The Few-Shot RE module implementation consists of several key components working together to enable effective relation extraction with limited training examples.

### System Components and Data Flow

```mermaid
flowchart TD
    subgraph "Few-Shot RE System"
        RD["REDataset<br>(Data Loading/Processing)"]
        BLM["BertLitModel<br>(Training Logic)"]
        BERT["AutoModelForMaskedLM<br>(Transformer Model)"]
        HC["Hydra Configuration<br>(config.yaml, train.yaml)"]
        
        subgraph "Data Processing"
            LW["get_label_word()<br>(Map Relations to Words)"]
            KS["generate_k_shot()<br>(Few-Shot Sampling)"]
        end
        
        subgraph "Training Pipeline"
            OP["Optimizer<br>(AdamW)"]
            SC["Scheduler<br>(Linear with Warmup)"]
            LS["Loss Calculation"]
        end
    end
    
    HC --> RD
    HC --> BLM
    RD --> LW
    RD --> KS
    KS --> RD
    LW --> RD
    RD --> BLM
    BLM --> BERT
    BLM --> OP
    OP --> SC
    BLM --> LS
    BERT --> LS
```

### Key Classes and Methods

- **REDataset**: Handles data loading, preprocessing, and tokenization
- **BertLitModel**: Contains the training logic, loss calculation, and evaluation metrics
- **get_label_word()**: Maps relation labels to their verbalized forms as tokens
- **generate_k_shot()**: Creates k-shot (few-shot) datasets from the original data

Sources: [example/re/few-shot/run.py:16-67](), [example/re/few-shot/predict.py:16-31]()

## Configuration

The Few-Shot RE module uses Hydra for configuration management, with settings defined in YAML files.

### Main Configuration Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `model_name_or_path` | Pre-trained model identifier | `bert-base-uncased` |
| `ptune_k` | Number of prompt tokens | 7 |
| `t_lambda` | Synergistic optimization parameter | 0.001 |
| `data_dir` | Dataset directory | `data/k-shot/8-1` |
| `max_seq_length` | Maximum sequence length | 256 |
| `batch_size` | Training batch size | 16 |
| `lr` | Learning rate | 3e-05 |
| `num_train_epochs` | Number of training epochs | 30 |
| `use_prompt` | Whether to use prompt-tuning | True |

The configuration can be customized through the YAML files in the `conf` directory.

Sources: [example/re/few-shot/conf/config.yaml:1-6](), [example/re/few-shot/conf/train.yaml:1-84]()

## Training Process

The training process for Few-Shot RE follows these steps:

1. **Data Preparation**: Loads and processes the few-shot dataset
2. **Model Initialization**: Initializes a pre-trained language model (BERT by default)
3. **Prompt Construction**: Sets up entity markers and prompt tokens
4. **Training Loop**: Trains the model with synergistic optimization
5. **Evaluation**: Evaluates the model on validation data using F1 score
6. **Model Saving**: Saves the best model based on validation performance

```mermaid
sequenceDiagram
    participant U as User
    participant R as run.py
    participant D as REDataset
    participant M as BertLitModel
    participant B as BERT Model
    participant O as Optimizer
    
    U->>R: Execute python run.py
    R->>R: Load configuration
    R->>D: Initialize dataset
    R->>D: Process label words
    R->>D: Generate k-shot samples
    R->>B: Initialize pre-trained model
    R->>M: Create BertLitModel
    R->>D: Setup data loaders
    
    loop For each epoch
        R->>M: Training step
        M->>B: Forward pass
        B->>M: Return logits
        M->>M: Calculate loss
        M->>O: Backpropagate and update
        
        R->>M: Validation step
        M->>M: Calculate metrics
        M->>R: Return F1 score
        
        alt Best F1 score
            R->>R: Save model checkpoint
        end
    end
```

Sources: [example/re/few-shot/run.py:33-157]()

## Prediction Process

The prediction process involves:

1. **Model Loading**: Loads a trained model from a checkpoint
2. **Data Processing**: Processes test data
3. **Inference**: Runs the model on test data
4. **Evaluation**: Calculates and reports test metrics

Sources: [example/re/few-shot/predict.py:31-78]()

## Usage Guide

### Installation

```
git clone https://github.com/zjunlp/DeepKE.git
cd DeepKE/example/re/few-shot
pip install -r requirements.txt
```

### Data Preparation

The module uses the SEMEVAL dataset by default:
```
wget 120.27.214.45/Data/re/few_shot/data.tar.gz
tar -xzvf data.tar.gz
```

Key data files:
- `rel2id.json`: Relation labels to IDs mapping
- `train.txt`: Training data
- `val.txt`: Validation data
- `test.txt`: Test data

Sources: [example/re/few-shot/README.md:24-54]()

### Training

```
python run.py
```

Training parameters can be configured in the YAML files:
- `conf/config.yaml`: Main configuration file
- `conf/train.yaml`: Training-specific configuration

### Prediction

```
python predict.py
```

Sources: [example/re/few-shot/README.md:56-65]()

## Data Augmentation

DeepKE provides data augmentation methods to enhance performance with limited labeled data. These methods are available in the `DA` directory under the few-shot RE module.

Sources: [example/re/few-shot/README.md:55](), [example/re/few-shot/README_CN.md:53]()

## Integration with Other DeepKE Components

The Few-Shot RE module can be integrated with other DeepKE components through the shared configuration system and data structures. The module adheres to the overall DeepKE architecture, making it compatible with the broader knowledge extraction pipeline.

## References

- Chen, X., Zhang, N., Xie, X., Deng, S., Yao, Y., Tan, C., Huang, F., Si, L., & Chen, H. (2022). KnowPrompt: Knowledge-aware Prompt-tuning with Synergistic Optimization for Relation Extraction. In Proceedings of the ACM Web Conference 2022 (WWW '22).

Sources: [example/re/few-shot/README.md:80-115]()

---

