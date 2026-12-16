<!-- source: DeepWiki mcp.deepwiki.com · repo ProsusAI/finBERT · page 5 Developer Guide · fetched 2026-11-12 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING](CONTRIBUTING)
- [finbert/finbert.py](finbert/finbert.py)

</details>



This guide provides technical information for developers who want to understand, modify, or extend the FinBERT codebase. It focuses on the core architecture, development workflow, and code organization to help you effectively work with the codebase.

For detailed information about the project structure, see [Project Structure](#5.1). For specific guidelines on extending the model for different financial NLP tasks, see [Extending the Model](#5.2).

## Core Components and Architecture

FinBERT is built upon BERT (Bidirectional Encoder Representations from Transformers) with specific adaptations for financial text analysis. The core components are implemented in the `finbert.py` file.

### High-level System Architecture

**FinBERT System Architecture Diagram**
```mermaid
graph TD
    A["FinBERT System"] --> B["Config Class"]
    A --> C["FinBert Class"]
    A --> D["predict() Function"]
    
    C --> E["prepare_model()"]
    C --> F["get_data()"]
    C --> G["create_the_model()"]
    C --> H["get_loader()"]
    C --> I["train()"]
    C --> J["evaluate()"]
    
    B -.-> C
    J -.-> D
```

Sources: [finbert/finbert.py:22-641]()

### Key Class Relationships

**FinBERT Class Relationships**
```mermaid
classDiagram
    class Config {
        +data_dir: str
        +bert_model: BertModel
        +model_dir: str
        +max_seq_length: int
        +train_batch_size: int
        +learning_rate: float
        +num_train_epochs: float
        +output_mode: str
        +discriminate: bool
        +gradual_unfreeze: bool
    }
    
    class FinBert {
        -config: Config
        -device: torch.device
        -tokenizer: AutoTokenizer
        -processor: FinSentProcessor
        +prepare_model(label_list)
        +get_data(phase)
        +create_the_model()
        +get_loader(examples, phase)
        +train(train_examples, model)
        +evaluate(model, examples)
    }
    
    class predict {
        <<function>>
        predict(text, model, write_to_csv, path, use_gpu, gpu_name, batch_size)
    }
    
    Config --> FinBert: "configures"
    FinBert ..> predict: "enables inference"
```

Sources: [finbert/finbert.py:23-111](), [finbert/finbert.py:114-578](), [finbert/finbert.py:581-640]()

## Development Workflow

### Setting Up for Development

To set up your development environment for FinBERT:

1. Clone the repository:
```bash
git clone https://github.com/ProsusAI/finBERT.git
cd finBERT
```

2. Review the CONTRIBUTING guide for important information about the contribution process.

Sources: [CONTRIBUTING:1-7]()

### Contribution Guidelines

When contributing to FinBERT:

1. Contact the maintainers before making significant changes at the email addresses listed in the CONTRIBUTING file.
2. If you find a bug, submit an issue or a pull request with a fix to the GitHub repository.

Sources: [CONTRIBUTING:1-7]()

## Core Classes Deep Dive

### The Config Class

The `Config` class stores all the configuration parameters for model training and evaluation.

```mermaid
graph TD
    A["Config.__init__()"] --> B["Store data paths"]
    A --> C["Store model parameters"]
    A --> D["Store training parameters"]
    A --> E["Store fine-tuning options"]
```

Key configuration parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| data_dir | Path for datasets | Required |
| bert_model | The BERT model to use | Required |
| model_dir | Path to save the model | Required |
| max_seq_length | Max sequence length | 64 |
| train_batch_size | Batch size for training | 32 |
| learning_rate | Learning rate | 5e-5 |
| num_train_epochs | Number of epochs | 10.0 |
| output_mode | Classification or regression | 'classification' |
| discriminate | Use discriminative fine-tuning | True |
| gradual_unfreeze | Gradually unfreeze layers | True |

Sources: [finbert/finbert.py:23-111]()

### The FinBert Class

The `FinBert` class is the central component, responsible for all aspects of model management.

```mermaid
flowchart TD
    A["FinBert"] --> B["prepare_model()"]
    A --> C["get_data()"]
    A --> D["create_the_model()"]
    A --> E["get_loader()"]
    A --> F["train()"]
    A --> G["evaluate()"]
    
    B --> B1["Set up processor"]
    B --> B2["Configure device"]
    B --> B3["Set random seeds"]
    B --> B4["Initialize tokenizer"]
    
    C --> C1["Load examples"]
    C --> C2["Calculate class weights"]
    
    D --> D1["Apply model configuration"]
    D --> D2["Set up discriminative learning rates if enabled"]
    D --> D3["Configure optimizer and scheduler"]
    
    E --> E1["Convert examples to features"]
    E --> E2["Create TensorDataset"]
    E --> E3["Create DataLoader with appropriate sampler"]
    
    F --> F1["Load validation data"]
    F --> F2["Train for specified epochs"]
    F --> F3["Validate after each epoch"]
    F --> F4["Save best model"]
    
    G --> G1["Make predictions"]
    G --> G2["Create evaluation DataFrame"]
```

Sources: [finbert/finbert.py:114-578]()

### The Prediction Function

The `predict` function handles the inference workflow for sentiment analysis.

```mermaid
flowchart LR
    A["predict()"] --> B["Tokenize text into sentences"]
    B --> C["Process sentences in batches"]
    C --> D["Create features for each sentence"]
    D --> E["Run model inference"]
    E --> F["Apply softmax to logits"]
    F --> G["Calculate sentiment scores"]
    G --> H["Return results DataFrame"]
```

Sources: [finbert/finbert.py:581-640]()

## Advanced Features

### Discriminative Fine-tuning

Discriminative fine-tuning applies different learning rates to different layers of the model. This technique is implemented in the `create_the_model` method.

**Discriminative Fine-tuning Implementation Flow**

```mermaid
flowchart TD
    A["create_the_model()"] --> B{"config.discriminate?"}
    B -->|"Yes"| C["Set up encoder parameter groups with layer-specific rates"]
    B -->|"No"| D["Use same learning rate for all parameters"]
    C --> E["Higher rates for higher layers"]
    E --> F["Create optimizer with grouped parameters"]
    D --> F
```

In the code, learning rates are calculated as:
```
lr / (dft_rate ** (12 - i))
```
where `i` is the layer number, resulting in lower learning rates for lower layers.

Sources: [finbert/finbert.py:210-293]()

### Gradual Unfreezing

Gradual unfreezing incrementally unfreezes layers during training, starting from the top (task-specific) layers. This technique is implemented in the `train` method.

**Gradual Unfreezing Implementation Flow**

```mermaid
flowchart TD
    A["train()"] --> B{"config.gradual_unfreeze?"}
    B -->|"Yes"| C["Initially freeze all BERT parameters"]
    B -->|"No"| D["All parameters trainable from start"]
    C --> E["Unfreeze layers progressively by epoch"]
    C --> F["Start with top layers"]
    F --> G["Move to lower layers"]
    E --> H["Continue training"]
    D --> H
```

Sources: [finbert/finbert.py:347-496]()

## Model Training and Evaluation Process

The training and evaluation process involves several key steps:

**Training and Evaluation Flow**

```mermaid
flowchart LR
    A["prepare_model()"] --> B["get_data('train')"]
    B --> C["create_the_model()"]
    C --> D["train()"]
    D --> E["evaluate()"]
    
    subgraph "Train Loop"
        D1["For each epoch"]
        D2["For each batch"]
        D3["Apply gradual unfreezing if enabled"]
        D4["Forward pass"]
        D5["Calculate loss"]
        D6["Backward pass"]
        D7["Update parameters"]
        D8["Validate model"]
        D9["Save if best performance"]
        
        D1 --> D2 --> D3 --> D4 --> D5 --> D6 --> D7 --> D2
        D1 --> D8 --> D9 --> D1
    end
    
    D --> D1
```

Sources: [finbert/finbert.py:347-496](), [finbert/finbert.py:498-578]()

## Key Implementation Details

### Data Processing

The data processing pipeline converts raw text into features that can be consumed by the model:

```mermaid
flowchart LR
    A["Raw Text"] --> B["InputExample objects"]
    B --> C["convert_examples_to_features()"]
    C --> D["InputFeatures objects"]
    D --> E["TensorDataset"]
    E --> F["DataLoader"]
```

Sources: [finbert/finbert.py:295-345]()

### Model Evaluation

The `evaluate` method processes examples and returns evaluation metrics:

```mermaid
flowchart TD
    A["evaluate()"] --> B["Create evaluation DataLoader"]
    B --> C["Set model to evaluation mode"]
    C --> D["For each batch"]
    D --> E["Run model inference"]
    E --> F["Calculate loss"]
    F --> G["Collect predictions and labels"]
    G --> H["Create evaluation DataFrame"]
```

Sources: [finbert/finbert.py:498-578]()

## Next Steps

For detailed information about the project structure, including key files and directories, see [Project Structure](#5.1).

For guidelines on extending or modifying the FinBERT model for different financial NLP tasks, see [Extending the Model](#5.2).

---

