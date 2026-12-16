<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/bert · page 6 Pre-training BERT · fetched 2026-11-24 -->

# Pre-training BERT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_pretraining.py](run_pretraining.py)

</details>



This document provides a comprehensive guide to pre-training BERT (Bidirectional Encoder Representations from Transformers) models. It covers the pre-training process, data preparation, implementation details, and best practices. For information about fine-tuning a pre-trained BERT model, see [Fine-tuning BERT](#4).

## 1. Introduction to Pre-training BERT

Pre-training is the first stage in BERT's two-stage approach. This phase trains the model on unlabeled text to learn general language representations before fine-tuning on specific downstream tasks. Pre-training is computationally expensive but only needs to be performed once for each language, after which the model can be fine-tuned for various tasks with minimal computational resources.

BERT uses an unsupervised pre-training approach with two objectives:
1. Masked Language Modeling (MLM)
2. Next Sentence Prediction (NSP)

```mermaid
flowchart LR
    A["Raw Text Corpus"] --> B["Create Pre-training Data"]
    B --> C["Pre-training"]
    C --> D["Pre-trained BERT Model"]
    D --> E1["Fine-tune for Classification"]
    D --> E2["Fine-tune for Question Answering"]
    D --> E3["Extract Features"]
    
    subgraph "Pre-training Phase"
        B
        C
    end
    
    subgraph "Fine-tuning Phase"
        E1
        E2
        E3
    end
```

**Diagram: BERT Two-Stage Workflow**

Sources: [README.md:289-307]()

## 2. Pre-training Tasks

BERT is pre-trained on two unsupervised tasks simultaneously to develop bidirectional language understanding.

### 2.1 Masked Language Modeling (MLM)

In MLM, approximately 15% of tokens in the input sequence are masked, and the model is trained to predict these masked tokens based on their context. This approach forces the model to develop bidirectional representations.

```mermaid
flowchart LR
    A["Input Text"] --> B["Tokenizer"]
    B --> C["Mask 15% of Tokens"]
    C --> D["BERT Model"]
    D --> E["Predict Masked Tokens"]
    
    subgraph "Example"
        F["Input: the man went to the [MASK] . he bought a [MASK] of milk."]
        G["Predict: [MASK1] = store; [MASK2] = gallon"]
    end
```

**Diagram: Masked Language Modeling Process**

Sources: [README.md:258-266](), [run_pretraining.py:240-282]()

### 2.2 Next Sentence Prediction (NSP)

For NSP, the model is trained on pairs of sentences and learns to predict whether the second sentence follows the first in the original text or is randomly sampled. This task helps the model understand relationships between sentences.

```mermaid
flowchart LR
    A["Sentence Pairs"] --> B["BERT Model"]
    B --> C["Predict Relationship"]
    C --> D1["IsNextSentence"]
    C --> D2["NotNextSentence"]
    
    subgraph "Example: IsNextSentence"
        E1["Sentence A: the man went to the store ."]
        E2["Sentence B: he bought a gallon of milk ."]
    end
    
    subgraph "Example: NotNextSentence"
        F1["Sentence A: the man went to the store ."]
        F2["Sentence B: penguins are flightless ."]
    end
```

**Diagram: Next Sentence Prediction Process**

Sources: [README.md:268-283](), [run_pretraining.py:285-305]()

## 3. Pre-training Data Preparation

Creating quality pre-training data is crucial for effective BERT models. The `create_pretraining_data.py` script handles this process.

### 3.1 Input Data Format

The input for pre-training should be a plain text file with:
- One sentence per line
- Document boundaries marked by empty lines
- High-quality text, ideally with proper sentence segmentation

### 3.2 Data Generation Process

```mermaid
flowchart TD
    A["Plain Text Corpus"] --> B["Sentence Segmentation"]
    B --> C["create_pretraining_data.py"]
    C --> D["TFRecord Files"]
    D --> E["run_pretraining.py"]
    
    subgraph "Data Creation Parameters"
        F["max_seq_length"]
        G["masked_lm_prob"]
        H["max_predictions_per_seq"]
        I["random_seed"]
        J["dupe_factor"]
    end
    
    F --> C
    G --> C
    H --> C
    I --> C
    J --> C
```

**Diagram: Pre-training Data Generation Workflow**

Sources: [README.md:884-918]()

The data generation process involves:
1. Sentence segmentation using an NLP toolkit like spaCy
2. Creating sequence pairs with the specified maximum length
3. Applying token masking for the MLM task
4. Creating sentence pairs for the NSP task
5. Serializing the examples into TFRecord format

The key parameters for data generation include:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| max_seq_length | Maximum length of input sequences | 128-512 |
| masked_lm_prob | Fraction of tokens to mask | 0.15 |
| max_predictions_per_seq | Maximum predictions per sequence | ~0.15 × max_seq_length |
| dupe_factor | Number of times to duplicate the input data with different masks | 5-10 |
| random_seed | Seed for reproducibility | Any integer |

Sources: [README.md:902-917]()

## 4. Pre-training Implementation

The pre-training process is implemented in `run_pretraining.py`. This script sets up the BERT model and training pipeline for both the MLM and NSP tasks.

### 4.1 Model Architecture

```mermaid
flowchart TD
    A["Input Sequences"] --> B["BERT Model"]
    B --> C1["MLM Head"]
    B --> C2["NSP Head"]
    C1 --> D1["Masked Token Predictions"]
    C2 --> D2["Next Sentence Predictions"]
    
    subgraph "BERT Core"
        E1["Embedding Layer"]
        E2["Transformer Encoder Stack"]
        E1 --> E2
    end
    
    subgraph "MLM Components"
        F1["get_masked_lm_output()"]
        F2["gather_indexes()"]
        F3["Transform Layer"]
        F4["Output Layer"]
    end
    
    subgraph "NSP Components"
        G1["get_next_sentence_output()"]
        G2["Pooled Output"]
        G3["Classification Layer"]
    end
```

**Diagram: BERT Pre-training Architecture**

Sources: [run_pretraining.py:109-237](), [run_pretraining.py:240-282](), [run_pretraining.py:285-305]()

### 4.2 Training Process

The pre-training process follows these steps:

1. Parse input TFRecord files containing pre-processed examples
2. Create the model and optimizer
3. Train the model to predict masked tokens and next sentences
4. Evaluate the model's performance
5. Save checkpoints for later fine-tuning

Key components of the implementation include:

| Component | Function | Purpose |
|-----------|----------|---------|
| model_fn_builder | [run_pretraining.py:109-237]() | Creates the model function for TPUEstimator |
| get_masked_lm_output | [run_pretraining.py:240-282]() | Implements the MLM task |
| get_next_sentence_output | [run_pretraining.py:285-305]() | Implements the NSP task |
| input_fn_builder | [run_pretraining.py:324-388]() | Creates input pipeline for training data |

Sources: [run_pretraining.py:406-486]()

### 4.3 Training Configuration

The pre-training script supports numerous configuration options:

```mermaid
flowchart LR
    A["run_pretraining.py"] --> B["Required Parameters"]
    A --> C["Optional Parameters"]
    
    subgraph "Required Parameters"
        B1["bert_config_file"]
        B2["input_file"]
        B3["output_dir"]
    end
    
    subgraph "Optional Parameters"
        C1["init_checkpoint"]
        C2["max_seq_length"]
        C3["learning_rate"]
        C4["num_train_steps"]
        C5["num_warmup_steps"]
        C6["train_batch_size"]
    end
```

**Diagram: Pre-training Configuration Parameters**

Sources: [run_pretraining.py:30-106]()

Example training command:

```bash
python run_pretraining.py \
  --input_file=/tmp/tf_examples.tfrecord \
  --output_dir=/tmp/pretraining_output \
  --do_train=True \
  --do_eval=True \
  --bert_config_file=$BERT_BASE_DIR/bert_config.json \
  --train_batch_size=32 \
  --max_seq_length=128 \
  --max_predictions_per_seq=20 \
  --num_train_steps=1000000 \
  --num_warmup_steps=10000 \
  --learning_rate=1e-4
```

Sources: [README.md:928-942]()

## 5. Hardware Requirements and Performance

Pre-training BERT is computationally intensive. The original BERT models were trained on multiple TPUs for several days.

### 5.1 Computational Requirements

| Model | Size | Parameters | Training Time | Hardware |
|-------|------|------------|--------------|----------|
| BERT-Base | 12-layer, 768-hidden, 12-heads | 110M | ~4 days | 4-16 Cloud TPUs |
| BERT-Large | 24-layer, 1024-hidden, 16-heads | 340M | ~4 days | 16 Cloud TPUs |

Sources: [README.md:291-295]()

### 5.2 Optimization Strategies

To optimize pre-training performance and resource usage:

1. **Two-phase training**: Train with shorter sequences (128 tokens) for most steps, then train with longer sequences (512 tokens) for fewer steps
2. **Use Cloud TPUs**: TPUs provide significant speedup over GPUs for BERT pre-training
3. **Batch size optimization**: Use the largest batch size that fits in memory
4. **Preemptible TPUs**: For cost savings, consider using preemptible Cloud TPUs
5. **Learning rate scheduling**: Use warmup steps followed by linear decay

Sources: [README.md:976-993]()

## 6. Tips and Best Practices

### 6.1 Pre-training Recommendations

1. **Data quality matters**: Use high-quality text corpora
2. **Domain-specific pre-training**: For specialized tasks, consider additional pre-training on domain-specific corpora
3. **Learning rate adjustment**: When starting from an existing checkpoint, use a smaller learning rate (e.g., 2e-5 instead of 1e-4)
4. **Vocabulary size**: If using a custom vocabulary, ensure you update the `vocab_size` in `bert_config.json`
5. **Sequence length strategy**: Train first on shorter sequences, then on longer sequences to learn positional embeddings efficiently

Sources: [README.md:962-986]()

### 6.2 Common Pre-training Datasets

While the original pre-training datasets aren't fully available, similar resources include:

| Dataset | Description | Size | Availability |
|---------|-------------|------|-------------|
| Wikipedia | Encyclopedia articles | ~3B words | Public dumps available |
| Project Gutenberg | Public domain books | ~200M words | Publicly available |
| Common Crawl | Web crawl data | Very large | Publicly available, requires filtering |

Sources: [README.md:996-1013]()

## 7. Conclusion

Pre-training BERT is a computationally intensive but crucial first step in creating powerful language models. While most users will leverage existing pre-trained models, understanding the pre-training process provides insights into BERT's capabilities and limitations.

For most applications, using existing pre-trained models and fine-tuning them for specific tasks is more practical than pre-training from scratch. For information about fine-tuning, see [Fine-tuning BERT](#4).

---

