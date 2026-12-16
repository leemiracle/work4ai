<!-- source: DeepWiki mcp.deepwiki.com · repo ProsusAI/finBERT · page 4 Usage and Examples · fetched 2026-11-12 -->

# Usage and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/finbert_training.ipynb](notebooks/finbert_training.ipynb)
- [scripts/predict.py](scripts/predict.py)

</details>



This page provides a high-level overview of how to use FinBERT for financial sentiment analysis. It covers the basic workflow, getting started steps, and usage examples. For detailed instructions on specific use cases, refer to the child pages: [Training](#4.1), [Prediction](#4.2), and [Web Service](#4.3).

## Overview of FinBERT Usage

FinBERT is a pre-trained NLP model for analyzing sentiment in financial texts. It can classify text into three sentiment categories: positive, negative, and neutral. The following diagram illustrates the typical usage workflow:

```mermaid
flowchart TD
    A["Financial Text Input"] --> B["Pre-processing Pipeline"]
    B --> C["FinBERT Model"]
    C --> D["Sentiment Analysis"]
    D --> E["Results"]
    
    subgraph "Results Format"
        E --> F["Classification Labels\n(positive/negative/neutral)"]
        E --> G["Probability Scores"]
        E --> H["Sentiment Score\n(positive_prob - negative_prob)"]
    end
    
    I["Pre-trained Models"] --> C
    
    subgraph "Usage Scenarios"
        J["Command-line Prediction"]
        K["Jupyter Notebook"]
        L["Web Service"]
    end
    
    C --> J
    C --> K
    C --> L
```

Sources: [README.md:69-71](), [notebooks/finbert_training.ipynb:762-777]()

## Getting Started

### Installation

FinBERT requires a specific environment setup. You can create and activate the required Conda environment:

```bash
conda env create -f environment.yml
conda activate finbert
```

Sources: [README.md:13-19]()

### Model Acquisition

You have two options for obtaining the FinBERT model:

1. **From Hugging Face (Recommended)**: The FinBERT sentiment analysis model is available on the Hugging Face model hub.

2. **Direct Download**: Alternatively, you can download the models from the provided links.

After downloading, the models should be organized as follows:

```
models/sentiment/<model_directory_name>/
├── pytorch_model.bin
└── config.json
```

Sources: [README.md:21-32]()

## Prediction Pipeline

The following diagram shows how the prediction process works in FinBERT:

```mermaid
graph TD
    A["Text Input"] --> B["Sentence Splitting\n(NLTK)"]
    B --> C["Input Processing"]
    
    subgraph "Input Processing"
        C1["Create InputExample Objects"]
        C2["Convert to InputFeatures"]
        C3["Tokenization"]
        C1 --> C2 --> C3
    end
    
    C --> C1
    
    C3 --> D["FinBERT Model\n(from_pretrained)"]
    D --> E["Model Inference"]
    E --> F["Softmax Probabilities"]
    
    F --> G1["Prediction Label"]
    F --> G2["Sentiment Score"]
    
    G1 --> H["Results DataFrame"]
    G2 --> H
    
    H --> I["CSV Output\n(Optional)"]
```

Sources: [scripts/predict.py:1-27](), [notebooks/finbert_training.ipynb:770-777](), [notebooks/finbert_training.ipynb:885-887]()

## Usage Examples

### Command-line Prediction

The simplest way to use FinBERT is through the `predict.py` script:

```bash
python predict.py --text_path test.txt --output_dir output/ --model_path models/classifier_model/finbert-sentiment
```

This command:
1. Reads text from `test.txt`
2. Loads the model from the specified path
3. Analyzes sentiment for each sentence in the text
4. Writes results to `output/predictions.csv`

Sources: [README.md:72-75](), [scripts/predict.py:1-27]()

### Using FinBERT in Python

For more flexibility, you can use FinBERT directly in Python code:

```python
# Load the model
from transformers import AutoModelForSequenceClassification
model = AutoModelForSequenceClassification.from_pretrained(
    'models/classifier_model/finbert-sentiment',
    num_labels=3
)

# Make predictions
from finbert.finbert import predict
result = predict(text, model)
```

The `result` is a DataFrame with the following columns:
- `sentence`: The original sentence
- `logit`: Probability values for each sentiment class
- `prediction`: Predicted sentiment label (positive, negative, or neutral)
- `sentiment_score`: Score calculated as (probability of positive - probability of negative)

Sources: [notebooks/finbert_training.ipynb:813-887]()

## Example Results

Here's an example of the prediction output:

| sentence | logit | prediction | sentiment_score |
|----------|-------|------------|-----------------|
| "Shares in the spin-off of South African e-commerce group Naspers surged more than 25%" | [0.93, 0.02, 0.05] | positive | 0.91 |
| "Apple's share price fell by around 7% in after-hours trading" | [0.01, 0.98, 0.01] | negative | -0.96 |
| "Prosus comprises Naspers' global empire of consumer internet assets" | [0.17, 0.01, 0.82] | neutral | 0.16 |

You can also calculate aggregate sentiment for a document:

```python
# Average sentiment score across all sentences
print(f'Average sentiment is {result.sentiment_score.mean():.2f}')
```

Sources: [notebooks/finbert_training.ipynb:1031-1037](), [notebooks/finbert_training.ipynb:1261-1270]()

## Code Components and Relationships

This diagram shows the key components involved in using FinBERT:

```mermaid
classDiagram
    class Config {
        +data_dir: str
        +bert_model: Model
        +num_train_epochs: float
        +model_dir: str
        +max_seq_length: int
        +train_batch_size: int
        +learning_rate: float
        +output_mode: str
        +discriminate: bool
        +gradual_unfreeze: bool
    }
    
    class FinBert {
        +config: Config
        +prepare_model()
        +get_data()
        +create_the_model()
        +train()
        +evaluate()
    }
    
    class predict_function {
        +predict(text, model, write_to_csv, path)
    }
    
    class predict_script {
        +argument_parsing
        +load_model
        +predict_on_file
    }
    
    Config --> FinBert: configures
    FinBert --> predict_function: uses
    predict_script --> predict_function: calls
    predict_function --> "transformers.AutoModelForSequenceClassification": uses
```

Sources: [notebooks/finbert_training.ipynb:145-166](), [scripts/predict.py:1-27]()

## Advanced Configuration

When training or fine-tuning FinBERT, you can configure various parameters:

```python
config = Config(
    data_dir=data_path,               # Path to data directory
    bert_model=model,                 # Base BERT model
    num_train_epochs=4,               # Number of training epochs
    model_dir=output_path,            # Where to save the model
    max_seq_length=48,                # Maximum sequence length
    train_batch_size=32,              # Batch size for training
    learning_rate=2e-5,               # Learning rate
    output_mode='classification',     # Output mode
    discriminate=True,                # Use discriminative learning rates
    gradual_unfreeze=True             # Gradually unfreeze layers
)
```

The last two parameters help prevent catastrophic forgetting during fine-tuning.

For quicker training with a trade-off in accuracy, you can freeze some layers:

```python
# Freeze the first 6 layers
freeze = 6
for param in model.bert.embeddings.parameters():
    param.requires_grad = False
    
for i in range(freeze):
    for param in model.bert.encoder.layer[i].parameters():
        param.requires_grad = False
```

Sources: [notebooks/finbert_training.ipynb:145-166](), [notebooks/finbert_training.ipynb:269-279]()

## Next Steps

- For detailed instructions on training FinBERT, see [Training](#4.1)
- For in-depth prediction methods, see [Prediction](#4.2)
- To deploy FinBERT as a web service, see [Web Service](#4.3)

---

