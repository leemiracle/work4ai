<!-- source: DeepWiki mcp.deepwiki.com · repo ProsusAI/finBERT · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



FinBERT is a pre-trained NLP model designed for financial sentiment analysis. It builds upon the BERT (Bidirectional Encoder Representations from Transformers) architecture by further training it on financial texts, making it specialized for understanding and analyzing financial language and sentiment.

This overview provides a high-level introduction to the FinBERT system, including its architecture, components, workflow, and usage patterns. For detailed information about specific aspects of the system, please refer to the corresponding sections in this wiki.

## System Architecture

FinBERT consists of several key components built around the base BERT model:

**System Architecture and Code Mapping**

```mermaid
graph TD
    A["FinBERT System"] --> B["Base BERT Model\nfrom_pretrained()"]
    A --> C["FinBERT Language Model\nmodels/language_model/pytorch_model.bin"]
    A --> D["FinBERT Sentiment Model\nmodels/classifier_model/finbert-sentiment/pytorch_model.bin"]
    
    B --> C
    C --> D
    
    E["Data Processing\nscripts/datasets.py"] --> C
    E --> D
    
    F["Training Pipeline\nfinbert_training.ipynb"] --> C
    F --> D
    
    G["Inference Pipeline\npredict.py"] --> H["Flask Web Service\nmain.py"]
    D --> G
    
    I["Configuration\nconfig.json, Config class"] --> A
```

Sources: README.md

The system builds upon the base BERT model, which is further trained on financial texts to create the FinBERT language model. This language model is then fine-tuned for sentiment analysis tasks, creating the FinBERT sentiment model. The system includes data processing components, a training pipeline, and an inference pipeline that can be accessed through a Flask web service.

**Important Note**: FinBERT implementation relies on Hugging Face's `pytorch_pretrained_bert` library, which is an earlier version of the `transformers` library. There are plans to migrate the code to `transformers` in the future.

## Key Classes and Relationships

The FinBERT system is built around several key classes that handle different aspects of model training and inference:

**Key Class Relationships**

```mermaid
classDiagram
    class Config {
        +data_dir: str
        +bert_model: str
        +model_dir: str
        +learning_rate: float
        +train_batch_size: int
        +num_train_epochs: float
        +output_mode: str
        +discriminate: bool
        +gradual_unfreeze: bool
    }
    
    class FinBert {
        -config: Config
        -device: torch.device
        -tokenizer: BertTokenizer
        -processor: FinSentProcessor
        +prepare_model()
        +get_data()
        +create_the_model()
        +train()
        +evaluate()
    }
    
    class InputExample {
        +guid: str
        +text: str
        +label: str
        +agree: int
    }
    
    class InputFeatures {
        +input_ids: List[int]
        +attention_mask: List[int]
        +token_type_ids: List[int]
        +label_id: int
    }
    
    class DataProcessor {
        +_read_tsv()
    }
    
    class FinSentProcessor {
        +get_examples()
        +get_labels()
        +_create_examples()
    }
    
    Config --> FinBert : configures
    DataProcessor <|-- FinSentProcessor : inherits
    FinSentProcessor ..> InputExample : creates
    InputExample ..> InputFeatures : converted via convert_examples_to_features
    FinBert ..> FinSentProcessor : uses
```

Sources: README.md

These classes work together to handle the entire pipeline from data processing to model training and evaluation:
- The `Config` class provides parameters for the `FinBert` class
- The `FinBert` class orchestrates model creation, training, and evaluation
- The `FinSentProcessor` processes financial sentiment data
- The `InputExample` class represents individual data instances 
- The `InputFeatures` class holds tokenized and processed features for model input

## Data Flow

The following diagram illustrates the data flow through the FinBERT system:

**Data Flow**

```mermaid
flowchart LR
    A["Financial Text Data\nFinancialPhraseBank-v1.0/Sentences_50Agree.txt"] --> B["Data Preparation\nscripts/datasets.py"]
    B --> C["Training/Validation/Test Sets\ndata/sentiment_data/train.csv, validation.csv, test.csv"]
    
    C --> D["FinBERT Training\nfinbert_training.ipynb, FinBert.train()"]
    D --> E["Trained FinBERT Model\nmodels/classifier_model/finbert-sentiment/pytorch_model.bin"]
    
    F["New Financial Text\ntest.txt"] --> G["Prediction Pipeline\npredict.py"]
    E --> G
    G --> H["Sentiment Predictions\noutput/predictions.csv"]
```

Sources: README.md

The process begins with financial text data, which is prepared and split into training, validation, and test sets using `datasets.py`. The training data is used to train the FinBERT model via the `finbert_training.ipynb` notebook. Once trained, the model can be used for sentiment predictions through the `predict.py` script, which produces a CSV file with sentences, probabilities for three sentiment labels (positive, negative, neutral), predictions, and sentiment scores.

## Datasets

FinBERT uses two main datasets:

1. **Reuters TRC2**: Used for further pre-training the language model in the financial domain. This dataset is not publicly available but researchers can apply for access.

2. **Financial PhraseBank**: Used for fine-tuning the model for sentiment analysis. This dataset contains financial sentences annotated with sentiment labels.

## Usage

The FinBERT system can be used in multiple ways:

**Usage Workflow**

```mermaid
graph TD
    A["User/Client"] --> |"1. Install"| B["Conda Environment\nconda env create -f environment.yml"]
    B --> |"2. Download"| C["Pre-trained Models\nmodels/classifier_model/finbert-sentiment/pytorch_model.bin"]
    C --> |"3a. Use"| D["Jupyter Notebook\nfinbert_training.ipynb"]
    C --> |"3b. Use"| E["Command-line Scripts\npython predict.py --text_path test.txt"]
    C --> |"3c. Use"| F["Flask Web Service\npython main.py"]
    
    D --> |"4a. Train Custom Model"| G["Custom FinBERT Model\nmodels/classifier_model/your-model/pytorch_model.bin"]
    E --> |"4b. Predict Sentiment"| H["CSV Predictions\noutput/predictions.csv"]
    F --> |"4c. API Requests"| I["JSON Responses\n{text: ..., sentiment: ..., score: ...}"]
```

Sources: README.md

### Installation and Model Download

Pre-trained models are available from:
- Hugging Face model hub ([ProsusAI/finbert](https://huggingface.co/ProsusAI/finbert))
- Direct download links provided in the README

The models should be placed in appropriate directories with a copy of `config.json`.

### Training and Prediction

Training is done using the `finbert_training.ipynb` notebook with configurable parameters:

```python
config = Config(
    data_dir=cl_data_path,
    bert_model=bertmodel,
    num_train_epochs=4.0,
    model_dir=cl_path,
    max_seq_length=64,
    train_batch_size=32,
    learning_rate=2e-5,
    output_mode='classification',
    warm_up_proportion=0.2,
    local_rank=-1,
    discriminate=True,
    gradual_unfreeze=True
)
```

Predictions can be made using the `predict.py` script:

```bash
python predict.py --text_path test.txt --output_dir output/ --model_path models/classifier_model/finbert-sentiment
```

## Advanced Training Techniques

FinBERT employs two specialized training techniques:

1. **Discriminative Learning Rates** (`discriminate=True`): Applies different learning rates to different layers of the model, allowing the earlier layers (which capture more general features) to be updated more slowly than the later layers (which capture task-specific features).

2. **Gradual Unfreezing** (`gradual_unfreeze=True`): Progressively unfreezes layers during training, starting from the top (output) layers and moving towards the bottom (input) layers.

These techniques help prevent catastrophic forgetting during fine-tuning, preserving knowledge acquired during pre-training while adapting to the specific task of sentiment analysis.

## Further Information

For more detailed information about specific aspects of the FinBERT system, please refer to the following pages:

- [Installation and Setup](#1.1): Detailed instructions for installing and setting up FinBERT
- [Model Architecture](#2): In-depth explanation of the FinBERT model architecture
- [Data Processing](#3): Overview of data processing in FinBERT
- [Usage and Examples](#4): Detailed usage examples and scenarios
- [Developer Guide](#5): Information for developers working with the FinBERT codebase

Sources: README.md

---

