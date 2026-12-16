<!-- source: DeepWiki mcp.deepwiki.com · repo rasbt/deeplearning-models · page 4 Transformer Models · fetched 2026-11-19 -->

# Transformer Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb](pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb)
- [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii.ipynb](pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii.ipynb)
- [pytorch-lightning_ipynb/transformer/figures/finetuning-i.png](pytorch-lightning_ipynb/transformer/figures/finetuning-i.png)
- [pytorch-lightning_ipynb/transformer/figures/finetuning-ii.png](pytorch-lightning_ipynb/transformer/figures/finetuning-ii.png)
- [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb](pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb)
- [pytorch_ipynb/transformer/distilbert-hf-finetuning.ipynb](pytorch_ipynb/transformer/distilbert-hf-finetuning.ipynb)
- [pytorch_ipynb/transformer/distilbert-v0.ipynb](pytorch_ipynb/transformer/distilbert-v0.ipynb)
- [pytorch_ipynb/transformer/figures/feature-extractor.jpeg](pytorch_ipynb/transformer/figures/feature-extractor.jpeg)
- [pytorch_ipynb/transformer/figures/finetuning-ii.png](pytorch_ipynb/transformer/figures/finetuning-ii.png)

</details>



This page provides an overview of the transformer-based models implemented in the deeplearning-models repository, focusing primarily on DistilBERT implementations. The page covers two main approaches: using transformers as feature extractors and fine-tuning transformer models for specific tasks. For general model training techniques and evaluations, see [Training and Evaluation](#5).

## 1. Overview of Transformer Implementations

The repository contains several implementations of transformer models, primarily focused on DistilBERT (a distilled version of BERT), which is used for natural language processing tasks. The implementations showcase different approaches to leveraging pre-trained transformer models:

1. **Feature Extraction**: Using a pre-trained transformer to extract features (embeddings) that can be fed into traditional machine learning models
2. **Fine-tuning**: Adapting the pre-trained transformer to specific downstream tasks by training some or all of the model parameters

These implementations are available in both PyTorch and PyTorch Lightning, with the latter providing a more structured approach to model training.

### Transformer Model Structure

```mermaid
graph TD
    subgraph "Transformer Model Architecture"
        A["Input Text"] --> B["Tokenizer"]
        B --> C["Token Embeddings"]
        C --> D["Transformer Layers"]
        D --> E["CLS Token Output"]
        
        subgraph "Feature Extraction Path"
            E --> F1["Feature Vector"]
            F1 --> G1["Traditional ML Classifier"]
            G1 --> H1["Classification Result"]
        end
        
        subgraph "Fine-tuning Path"
            E --> F2["Pre-classifier Layer"]
            F2 --> G2["Classifier Head"]
            G2 --> H2["Classification Result"]
        end
    end
```

Sources:
- [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb:15-19]()
- [pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb:15-19]()
- [pytorch_ipynb/transformer/distilbert-hf-finetuning.ipynb:15-17]()

## 2. DistilBERT as a Feature Extractor

This approach uses a pre-trained DistilBERT model to extract fixed feature representations (embeddings) from text, which are then fed to traditional machine learning classifiers.

### Feature Extraction Workflow

```mermaid
sequenceDiagram
    participant Input as "Input Text"
    participant Tokenizer as "DistilBERT Tokenizer"
    participant Model as "DistilBERT Model"
    participant Extract as "Feature Extraction (CLS Token)"
    participant Classifier as "ML Classifier (Random Forest/Logistic Regression)"
    
    Input->>Tokenizer: Raw text
    Tokenizer->>Model: input_ids, attention_mask
    Model->>Extract: last_hidden_state
    Extract->>Classifier: CLS token embeddings (768-dim)
    Classifier->>Classifier: Train on embeddings
    Classifier-->>Input: Prediction on new text
```

Sources:
- [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb:15-19]()
- [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb:752-761]()
- [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb:849-854]()

### Implementation Details

The feature extraction process involves the following steps:

1. **Data Loading and Preparation**: The IMDB movie review dataset is loaded, which consists of 50k movie reviews with sentiment labels (0: negative, 1: positive).

2. **Tokenization**: Text is tokenized using the DistilBERT tokenizer from Hugging Face.
   ```python
   tokenizer = AutoTokenizer.from_pretrained("distilbert-base-uncased")
   ```

3. **Model Initialization**: A pre-trained DistilBERT model is loaded without the classification head.
   ```python
   model = AutoModel.from_pretrained("distilbert-base-uncased")
   ```

4. **Feature Extraction**: The model is used to extract features from the text. Specifically, the [CLS] token output (first token) is extracted from the last hidden state as a fixed-length representation of the text.
   ```python
   # Extract CLS token (first token) as the document representation
   cls_token_output = test_output.last_hidden_state[:, 0]
   ```

5. **Traditional ML Classifiers**: The extracted features are used to train traditional machine learning models, such as Random Forest or Logistic Regression.

### Results and Performance

The feature extraction approach shows good performance for sentiment classification:

| Model | Training Accuracy | Validation Accuracy | Test Accuracy |
|-------|-------------------|---------------------|---------------|
| Random Forest | 1.0 | 0.8408 | 0.8324 |
| Logistic Regression | 0.886 | 0.883 | 0.879 |

Sources:
- [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb:938-986]()

## 3. Fine-tuning Transformer Models

Fine-tuning adapts the pre-trained transformer model to specific downstream tasks by updating some or all of the model parameters.

### 3.1 Last Layers Fine-tuning

This approach freezes the early layers of the pre-trained model and only fine-tunes the later layers and classification head, which is an efficient way to adapt the model to a new task while minimizing computational resources.

```mermaid
graph TD
    subgraph "DistilBERT Model"
        A["Embedding Layer (Frozen)"] --> B["Transformer Layers 1-5 (Frozen)"]
        B --> C["Last Transformer Layer (Trainable)"]
        C --> D["Pre-classifier (Trainable)"]
        D --> E["Classifier Head (Trainable)"]
    end
    
    F["Input Text"] --> A
    E --> G["Classification Output"]
```

Sources:
- [pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb:15-19]()
- [pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb:878-891]()
- [pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb:886-904]()

### 3.2 Full Model Fine-tuning

This approach fine-tunes all layers of the pre-trained model, which can potentially yield better performance but requires more computational resources.

```mermaid
graph TD
    subgraph "DistilBERT Model"
        A["Embedding Layer (Trainable)"] --> B["Transformer Layers (All Trainable)"]
        B --> C["Pre-classifier (Trainable)"]
        C --> D["Classifier Head (Trainable)"]
    end
    
    E["Input Text"] --> A
    D --> F["Classification Output"]
```

Sources:
- [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii.ipynb:15-17]()
- [pytorch_ipynb/transformer/distilbert-hf-finetuning.ipynb:15-17]()

### 3.3 Implementation with PyTorch Lightning

The repository implements fine-tuning using PyTorch Lightning, which provides a more structured approach to model training, including automatic handling of training loops, device management, and logging.

```python
class DistilBERTClassifier(pl.LightningModule):
    def __init__(self, n_classes, learning_rate=2e-5):
        super().__init__()
        self.n_classes = n_classes
        self.learning_rate = learning_rate
        self.model = AutoModelForSequenceClassification.from_pretrained(
            "distilbert-base-uncased", num_labels=n_classes)
        
    def forward(self, input_ids, attention_mask, labels=None):
        return self.model(
            input_ids=input_ids,
            attention_mask=attention_mask,
            labels=labels
        )
    
    def training_step(self, batch, batch_idx):
        outputs = self(
            input_ids=batch["input_ids"],
            attention_mask=batch["attention_mask"],
            labels=batch["label"]
        )
        self.log("train_loss", outputs.loss)
        return outputs.loss
    
    # Validation, test steps, and optimizer configuration...
```

The PyTorch Lightning implementation includes:

1. **Data Module**: Encapsulating data loading, preparation, and batching
2. **Model Module**: Handling forward pass, loss calculation, and optimization
3. **Trainer**: Simplifying the training loop, validation, and testing

Sources:
- [pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb]()
- [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii.ipynb]()

## 4. Implementation Patterns and Workflows

The transformer models in the repository follow consistent patterns for data preparation, model creation, and training.

### 4.1 Data Preprocessing Workflow

```mermaid
flowchart TD
    A["Load Dataset"] --> B["Tokenize Text"]
    B --> C["Create Dataset Class"]
    C --> D["Create DataLoaders"]
    D --> E["Feed to Model"]
    
    subgraph "Tokenization"
        B1["Split into tokens"] --> B2["Convert to IDs"]
        B2 --> B3["Add special tokens"]
        B3 --> B4["Create attention mask"]
        B4 --> B5["Pad/truncate sequences"]
    end
    
    B --> B1
```

Sources:
- [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb:672-691]()
- [pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb:677-699]()

### 4.2 PyTorch vs. PyTorch Lightning Implementation

|                       | PyTorch Implementation | PyTorch Lightning Implementation |
|-----------------------|------------------------|----------------------------------|
| **Training Loop**     | Manual                 | Automatic                        |
| **Device Management** | Manual                 | Automatic                        |
| **Logging**           | Manual                 | Automatic with callbacks         |
| **Code Structure**    | More flexible          | More structured                  |
| **Learning Process**  | Lower abstraction      | Higher abstraction               |

### 4.3 Key Components and Classes

The transformer implementations use the following key components:

1. **Tokenizer**: `AutoTokenizer` from Hugging Face, configured for DistilBERT
2. **Models**:
   - Feature Extraction: `AutoModel` for base model without classification head
   - Fine-tuning: `AutoModelForSequenceClassification` for classification
3. **Dataset Classes**: Custom classes implementing PyTorch's `Dataset` for efficient data loading
4. **Training Utilities**: Either manual training loops or PyTorch Lightning's `Trainer` class

## 5. Applications and Use Cases

### 5.1 Sentiment Analysis

The most common application demonstrated in the repository is sentiment analysis using the IMDB movie reviews dataset:

- 50,000 movie reviews labeled as positive (1) or negative (0)
- Binary classification task
- Both feature extraction and fine-tuning approaches show good performance

### 5.2 Multi-label Classification

The repository also demonstrates multi-label classification with DistilBERT using the toxicity dataset:

- Classifying text into multiple toxicity categories
- Each text can belong to multiple categories
- Fine-tuning approach for multi-label output

Sources:
- [pytorch_ipynb/transformer/distilbert-v0.ipynb:15-20]()

## 6. Summary

The transformer model implementations in this repository provide comprehensive examples of how to:

1. Use pre-trained transformer models (specifically DistilBERT) as feature extractors
2. Fine-tune transformer models for specific tasks
3. Implement transformers in both PyTorch and PyTorch Lightning
4. Apply transformers to text classification tasks

These implementations serve as useful starting points for applying transformer models to other NLP tasks and datasets.

---

