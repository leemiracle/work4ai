<!-- source: DeepWiki mcp.deepwiki.com · repo ProsusAI/finBERT · page 2 Model Architecture · fetched 2026-11-12 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.json](config.json)
- [finbert/finbert.py](finbert/finbert.py)

</details>



This document provides a detailed technical explanation of the FinBERT model architecture. FinBERT is a domain-specific language model fine-tuned on financial text, built upon the BERT (Bidirectional Encoder Representations from Transformers) architecture. This page focuses on the core architecture components, the model structure, and the advanced fine-tuning techniques used in FinBERT. For information about using the model for predictions, see [Usage and Examples](#4).

## Base Architecture Overview

FinBERT uses the BERT base architecture with specific adaptations for financial domain tasks. The model follows the standard transformer-based architecture with bidirectional attention.

```mermaid
graph TD
    A["Input Financial Text"] --> B["BERT Tokenizer"]
    B --> C["Token Embeddings"]
    C --> D["Transformer Encoder"]
    
    subgraph "Transformer Encoder Stack"
        D --> E["Encoder Layer 1"]
        E --> F["Encoder Layer 2"]
        F --> G["..."]
        G --> H["Encoder Layer 12"]
    end
    
    H --> I["Pooler Layer"]
    I --> J["Classification Layer"]
    J --> K["Output (Sentiment Prediction)"]
```

Sources: [finbert/finbert.py:114-176]()/[config.json:1-13]()

## Core Components

### Configuration

The model uses the standard BERT base uncased configuration:

| Parameter | Value |
|-----------|-------|
| Hidden Size | 768 |
| Number of Hidden Layers | 12 |
| Number of Attention Heads | 12 |
| Intermediate Size | 3072 |
| Hidden Activation | GELU |
| Hidden Dropout Probability | 0.1 |
| Attention Dropout Probability | 0.1 |
| Max Position Embeddings | 512 |
| Vocabulary Size | 30522 |

Sources: [config.json:1-13]()

### Class Structure

The model implementation has two main classes:

```mermaid
classDiagram
    class Config {
        +data_dir: str
        +bert_model: BertModel
        +model_dir: str
        +max_seq_length: int
        +learning_rate: float
        +num_train_epochs: float
        +output_mode: str
        +discriminate: bool
        +gradual_unfreeze: bool
        +encoder_no: int
    }
    
    class FinBert {
        -config: Config
        -device: torch.device
        -tokenizer: AutoTokenizer
        -processor: Processor
        +prepare_model(label_list)
        +get_data(phase)
        +create_the_model()
        +train(train_examples, model)
        +evaluate(model, examples)
    }
    
    Config --> FinBert: used by
```

Sources: [finbert/finbert.py:23-111]()/[finbert/finbert.py:114-176]()

## Implementation Details

### Model Initialization

The FinBERT model initializes a pre-trained BERT model and configures it for financial sentiment analysis:

1. Loads the tokenizer from `bert-base-uncased` (line 21)
2. Configures the `FinSentProcessor` for handling financial sentiment data (line 171)
3. Prepares the model for either classification or regression (lines 137-139)

Sources: [finbert/finbert.py:123-176]()

### Advanced Fine-tuning Techniques

FinBERT implements two advanced fine-tuning techniques that enhance performance:

#### 1. Discriminative Learning Rates

Different layers in the model use different learning rates, with a descending pattern from top to bottom layers:

```mermaid
graph TD
    subgraph "Learning Rate Distribution"
        A["Classifier Layer"] --> |"Base LR"| B["Pooler Layer"]
        B --> |"Base LR"| C["Higher Encoder Layers"]
        C --> |"Decreased LR"| D["Middle Encoder Layers"]
        D --> |"Further Decreased LR"| E["Lower Encoder Layers"]
        E --> |"Lowest LR (Base/DFT_RATE^13)"| F["Embedding Layer"]
    end
```

Implementation details:
- Uses a discrimination rate (`dft_rate`) of 1.2
- Sets learning rate for layer i to: `lr / (dft_rate^(12-i))`
- Embedding layer gets the lowest rate: `lr / (dft_rate^13)`

Sources: [finbert/finbert.py:222-278]()

#### 2. Gradual Unfreezing

Layers are progressively unfrozen during training to allow careful adaptation of the model:

```mermaid
graph TD
    A["Training Process"] --> B["1. Freeze All Parameters"]
    B --> C["2. Unfreeze Top Layer"]
    C --> D["3. Gradually Unfreeze Lower Layers"]
    D --> E["4. Finally Unfreeze Embedding Layer"]
```

The code implements this by:
- Initially freezing all BERT parameters at the start of training
- Unfreezing encoder layers from top to bottom as training progresses
- Unfreezing the embedding layer last

Sources: [finbert/finbert.py:387-406]()

## Input-Output Flow

The data flow through the model follows this pattern:

```mermaid
flowchart LR
    A["Financial Text"] --> B["Tokenization"]
    B --> C["Convert to Features"]
    C --> D["Forward Pass Through Model"]
    D --> E["Logits"]
    
    subgraph "Forward Pass"
        F["Word Embeddings"] --> G["Attention Layers"]
        G --> H["Feed Forward Networks"]
        H --> I["Pooler"]
        I --> J["Classification Head"]
    end
    
    E --> K["Apply Softmax"]
    K --> L["Sentiment Prediction\n(Positive/Negative/Neutral)"]
```

Sources: [finbert/finbert.py:581-640]()

## Loss Function and Training

The model uses different loss functions depending on the task type:

- **Classification**: Cross-Entropy Loss with class weights (handles imbalanced datasets)
- **Regression**: Mean Squared Error Loss

During training, the process includes:
1. Preparing batches with input IDs, attention masks, and token type IDs
2. Forward pass through the model
3. Loss calculation based on output mode
4. Backward pass and optimizer step
5. Validation after each epoch

Sources: [finbert/finbert.py:347-496]()

## Prediction Pipeline

For inference, the model processes text through these steps:

1. Sentence tokenization using NLTK
2. BERT tokenization on each sentence
3. Forward pass through the model to get logits
4. Apply softmax to convert logits to probabilities
5. Calculate sentiment score as: `positive_probability - negative_probability`
6. Map prediction to sentiment label

Sources: [finbert/finbert.py:581-640]()

This architecture enables FinBERT to effectively capture financial sentiment in text, with the advanced fine-tuning techniques providing better adaptation to the financial domain compared to vanilla BERT models.

---

