<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenNRE · page 7 Usage Examples · fetched 2026-11-19 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [example/test_multilabel_bert.py](example/test_multilabel_bert.py)
- [example/test_multilabel_cnn.py](example/test_multilabel_cnn.py)
- [example/train_supervised_bert.py](example/train_supervised_bert.py)
- [example/train_supervised_cnn.py](example/train_supervised_cnn.py)
- [requirements.txt](requirements.txt)
- [tests/test_inference.py](tests/test_inference.py)

</details>



This page provides practical examples of how to use the OpenNRE toolkit for various relation extraction tasks. We cover both inference with pre-trained models and training new models with different architectures and datasets. For information about the system architecture and components, see [System Architecture](#2).

## Quick Start with Pre-trained Models

OpenNRE provides several pre-trained models that can be used immediately for relation extraction tasks without training. This section demonstrates how to use these models for inference.

### Loading a Pre-trained Model

You can easily load a pre-trained model using the `get_model` function:

```python
import opennre
model = opennre.get_model('wiki80_cnn_softmax')
```

The first time you run this code, it will download the model checkpoint and required data files automatically.

### Performing Inference

Once the model is loaded, you can use the `infer` method to extract relations from text:

```python
result = model.infer({
    'text': 'He was the son of Máel Dúin mac Máele Fithrich, and grandson of the high king Áed Uaridnach (died 612).',
    'h': {'pos': (18, 46)},  # Position of head entity (son)
    't': {'pos': (78, 91)}   # Position of tail entity (grandson)
})

# Output: ('father', 0.5108704566955566)
```

The `infer` method returns a tuple containing the predicted relation and its confidence score.

### Using GPU Acceleration

To run inference on GPU:

```python
model = model.cuda()
result = model.infer({...})  # Same inference call as above
```

### Available Pre-trained Models

OpenNRE provides the following pre-trained models:

| Model Name | Dataset | Encoder Type | Description |
|------------|---------|--------------|-------------|
| `wiki80_cnn_softmax` | Wiki80 | CNN | CNN encoder with softmax classification |
| `wiki80_bert_softmax` | Wiki80 | BERT | BERT encoder with softmax classification | 
| `wiki80_bertentity_softmax` | Wiki80 | BERT | BERT encoder with entity representation concatenation |
| `tacred_bert_softmax` | TACRED | BERT | BERT encoder for TACRED dataset |
| `tacred_bertentity_softmax` | TACRED | BERT | BERT encoder with entity representation for TACRED |

Sources: [README.md:95-123]()

## Model Inference Workflow

The following diagram illustrates the workflow for performing inference with a pre-trained model:

```mermaid
sequenceDiagram
    participant User
    participant get_model as "opennre.get_model()"
    participant Model as "SoftmaxNN/SigmoidNN"
    participant Encoder as "BERTEncoder/CNNEncoder"
    participant infer as "model.infer()"
    
    User->>get_model: Load pre-trained model
    get_model->>Model: Initialize model
    Model->>Encoder: Initialize encoder
    User->>infer: Send text with entity positions
    infer->>Encoder: Tokenize text
    Encoder->>Encoder: Process text into embeddings
    Encoder->>Model: Return embeddings
    Model->>Model: Classify relation
    Model->>User: Return (relation, confidence)
```

Sources: [README.md:95-107](), [tests/test_inference.py:6-11]()

## Training Custom Models

OpenNRE allows you to train custom relation extraction models on various datasets. This section provides examples for different training scenarios.

### Training a BERT-based Model

The following example shows how to train a BERT-based model on the Wiki80 dataset:

```bash
python example/train_supervised_bert.py \
    --pretrain_path bert-base-uncased \
    --dataset wiki80 \
    --batch_size 64 \
    --max_epoch 3
```

Key parameters:
- `--pretrain_path`: The pre-trained BERT model to use
- `--dataset`: The dataset to train on
- `--pooler`: Entity representation method (`cls` or `entity`)
- `--batch_size`: Training batch size
- `--max_epoch`: Number of training epochs

Sources: [example/train_supervised_bert.py:19-54](), [README.md:145-148]()

### Training a CNN-based Model

To train a CNN model on the Wiki80 dataset:

```bash
python example/train_supervised_cnn.py \
    --dataset wiki80 \
    --encoder cnn \
    --batch_size 160 \
    --lr 0.1
```

Key parameters:
- `--encoder`: Encoder type (`cnn` or `pcnn`)
- `--dataset`: Dataset name
- `--batch_size`: Training batch size
- `--lr`: Learning rate
- `--max_epoch`: Number of training epochs

Sources: [example/train_supervised_cnn.py:19-50]()

### Training Bag-level Models

For distant supervision settings with multiple sentences per entity pair, you can train bag-level models:

```bash
python example/train_bag_cnn.py \
    --metric auc \
    --dataset nyt10m \
    --batch_size 160 \
    --lr 0.1 \
    --weight_decay 1e-5 \
    --max_epoch 100 \
    --encoder pcnn \
    --aggr att
```

Key parameters:
- `--encoder`: Encoder type (`cnn` or `pcnn`)
- `--aggr`: Aggregation method for bags (`att`, `avg`, or `one`)
- `--metric`: Evaluation metric (`auc` or `micro_f1`)

Sources: [README.md:129-141]()

## Training Workflow

The following diagram illustrates the workflow for training a model:

```mermaid
graph TD
    subgraph "Input Configuration"
        config["Command Line Args"]
    end
    
    subgraph "Data Preparation"
        download["opennre.download()"]
        dataset["Dataset Loading"]
        encoder_init["Initialize Encoder"]
        model_init["Initialize Model"]
        framework_init["Initialize Framework"]
    end
    
    subgraph "Training Process"
        train["framework.train_model()"]
        train_loop["Training Loop"]
        eval["Validation"]
        save["Save Checkpoint"]
    end
    
    subgraph "Testing"
        load["Load Best Checkpoint"]
        test["Evaluate on Test Set"]
        metrics["Output Metrics"]
    end
    
    config-->download
    download-->dataset
    config-->encoder_init
    encoder_init-->model_init
    model_init-->framework_init
    dataset-->framework_init
    
    framework_init-->train
    train-->train_loop
    train_loop-->eval
    eval-->save
    eval-->train_loop
    
    save-->load
    load-->test
    test-->metrics
```

Sources: [example/train_supervised_bert.py:62-142](), [example/train_supervised_cnn.py:57-157]()

## Model Architecture

This diagram shows how encoders and models are connected in OpenNRE:

```mermaid
graph TD
    subgraph "Text Input"
        text["Text with Entity Positions"]
    end
    
    subgraph "Encoders"
        bert["BERTEncoder"]
        bert_entity["BERTEntityEncoder"]
        cnn["CNNEncoder"]
        pcnn["PCNNEncoder"]
    end
    
    subgraph "Models"
        softmax["SoftmaxNN"]
        sigmoid["SigmoidNN"]
        bag_att["BagAttention"]
        bag_avg["BagAverage"]
        bag_one["BagOne"]
    end
    
    subgraph "Frameworks"
        sent_re["SentenceRE"]
        bag_re["BagRE"]
        multilabel["MultiLabelSentenceRE"]
    end
    
    text-->bert
    text-->bert_entity
    text-->cnn
    text-->pcnn
    
    bert-->softmax
    bert-->sigmoid
    bert_entity-->softmax
    bert_entity-->sigmoid
    cnn-->softmax
    cnn-->sigmoid
    cnn-->bag_att
    cnn-->bag_avg
    cnn-->bag_one
    pcnn-->bag_att
    pcnn-->bag_avg
    pcnn-->bag_one
    
    softmax-->sent_re
    softmax-->multilabel
    sigmoid-->sent_re
    sigmoid-->multilabel
    bag_att-->bag_re
    bag_avg-->bag_re
    bag_one-->bag_re
```

Sources: [README.md:25-26]()

## Advanced Usage Examples

### Multi-label Classification

For scenarios where a sentence can have multiple relations, you can use the `MultiLabelSentenceRE` framework:

```python
# Define model components 
sentence_encoder = opennre.encoder.BERTEntityEncoder(...)
model = opennre.model.SoftmaxNN(sentence_encoder, len(rel2id), rel2id)

# Use MultiLabelSentenceRE framework 
framework = opennre.framework.MultiLabelSentenceRE(
    train_path=args.train_file,
    val_path=args.val_file,
    test_path=args.test_file,
    model=model,
    batch_size=64,
    max_epoch=3
)

# Train and evaluate
framework.train_model('micro_f1')
```

Sources: [example/test_multilabel_bert.py:117-135]()

### Using Custom Datasets

To use your own datasets:

```python
framework = opennre.framework.SentenceRE(
    train_path='path/to/train.txt',
    val_path='path/to/val.txt',
    test_path='path/to/test.txt',
    model=model,
    batch_size=64,
    max_epoch=10
)
```

Your data files should be in the OpenNRE format, with each line containing a JSON object with text, entity positions, and relation labels.

Sources: [example/train_supervised_bert.py:80-89]()

### Data Processing Workflow

```mermaid
sequenceDiagram
    participant File as "Dataset File"
    participant Loader as "SentenceREDataLoader"
    participant Dataset as "SentenceREDataset"
    participant Encoder as "SentenceEncoder"
    participant Model as "Relation Model"
    
    File->>Dataset: Load JSON data
    Dataset->>Loader: Create batches
    Loader->>Encoder: Process text/entities
    Encoder->>Encoder: Tokenize
    Encoder->>Encoder: Generate embeddings
    Encoder->>Model: Forward pass
    Model->>Model: Predict relations
```

Sources: [example/train_supervised_bert.py:95-114](), [example/train_supervised_cnn.py:90-126]()

## Common Parameters for Training Scripts

The following table lists common parameters used in OpenNRE training scripts:

| Parameter | Description | Default | Example Values |
|-----------|-------------|---------|---------------|
| `--dataset` | Dataset to use | `none` | `wiki80`, `semeval`, `tacred` |
| `--encoder` | Type of encoder | `cnn` | `cnn`, `pcnn` |
| `--pretrain_path` | Pre-trained model path | `bert-base-uncased` | `bert-base-uncased` |
| `--batch_size` | Batch size for training | `64` for BERT, `160` for CNN | `32`, `64`, `160` |
| `--lr` | Learning rate | `2e-5` for BERT, `0.1` for CNN | `1e-5`, `1e-4`, `0.01` |
| `--max_epoch` | Maximum training epochs | `3` for BERT, `100` for CNN | `3`, `10`, `100` |
| `--max_length` | Maximum sequence length | `128` | `64`, `128`, `256` |
| `--weight_decay` | Weight decay for regularization | `1e-5` | `1e-6`, `1e-5`, `1e-4` |
| `--seed` | Random seed | `42` | any integer |
| `--metric` | Evaluation metric | `micro_f1` | `micro_f1`, `auc`, `acc` |

Sources: [example/train_supervised_bert.py:20-58](), [example/train_supervised_cnn.py:19-54](), [README.md:130-140]()

---

