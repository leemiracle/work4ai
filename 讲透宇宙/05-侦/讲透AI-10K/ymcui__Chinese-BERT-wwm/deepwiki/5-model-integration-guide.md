<!-- source: DeepWiki mcp.deepwiki.com · repo ymcui/Chinese-BERT-wwm · page 5 Model Integration Guide · fetched 2026-11-19 -->

# Model Integration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)

</details>



This guide provides comprehensive instructions for integrating Chinese-BERT-wwm models into your applications. It covers three primary integration methods: Hugging Face Transformers, PaddleHub, and direct download from repositories. For detailed information about model architecture and performance, please refer to [Model Architecture](#2) and [Performance Evaluation](#6).

## Available Models

Before diving into integration methods, let's review the available pre-trained models:

| Model Name | Description | Architecture | Training Data |
|------------|-------------|--------------|---------------|
| BERT-wwm | Original Chinese BERT with Whole Word Masking | 12-layer, 768-hidden, 12-heads | Chinese Wikipedia (0.4B tokens) |
| BERT-wwm-ext | Extended version with more training data | 12-layer, 768-hidden, 12-heads | Wiki + Extended Data (5.4B tokens) |
| RoBERTa-wwm-ext | RoBERTa-style with WWM and no NSP | 12-layer, 768-hidden, 12-heads | Wiki + Extended Data (5.4B tokens) |
| RoBERTa-wwm-ext-large | Large architecture version | 24-layer, 1024-hidden, 16-heads | Wiki + Extended Data (5.4B tokens) |
| RBT3 | 3-layer version of RoBERTa-wwm-ext | 3-layer, 768-hidden, 12-heads | Same as RoBERTa-wwm-ext |
| RBTL3 | 3-layer version of RoBERTa-wwm-ext-large | 3-layer, 1024-hidden, 16-heads | Same as RoBERTa-wwm-ext-large |

Sources: [README.md:100-130](), [README.md:185-201]()

## Integration Methods Overview

The following diagram illustrates the three main methods to integrate Chinese-BERT-wwm models into your applications:

```mermaid
flowchart TD
    subgraph "Pre-trained Models"
        direction LR
        BERT_WWM["BERT-wwm"]
        BERT_WWM_EXT["BERT-wwm-ext"]
        ROBERTA_WWM_EXT["RoBERTa-wwm-ext"]
        ROBERTA_WWM_EXT_LARGE["RoBERTa-wwm-ext-large"]
        RBT3["RBT3"]
        RBTL3["RBTL3"]
    end

    subgraph "Integration Methods"
        direction TB
        HF["Hugging Face\nTransformers"]
        PH["PaddleHub"]
        DD["Direct Download"]
    end

    subgraph "Application"
        direction LR
        FINE_TUNE["Fine-tuning"]
        INFERENCE["Inference"]
        EMBED["Text Embedding"]
    end

    BERT_WWM --- HF
    BERT_WWM_EXT --- HF
    ROBERTA_WWM_EXT --- HF
    ROBERTA_WWM_EXT_LARGE --- HF
    RBT3 --- HF
    RBTL3 --- HF

    BERT_WWM --- PH
    BERT_WWM_EXT --- PH
    ROBERTA_WWM_EXT --- PH
    ROBERTA_WWM_EXT_LARGE --- PH
    RBT3 --- PH
    RBTL3 --- PH

    BERT_WWM --- DD
    BERT_WWM_EXT --- DD
    ROBERTA_WWM_EXT --- DD
    ROBERTA_WWM_EXT_LARGE --- DD
    RBT3 --- DD
    RBTL3 --- DD

    HF --> FINE_TUNE
    HF --> INFERENCE
    HF --> EMBED

    PH --> FINE_TUNE
    PH --> INFERENCE
    PH --> EMBED

    DD --> FINE_TUNE
    DD --> INFERENCE
    DD --> EMBED
```

Sources: [README.md:162-201]()

## Hugging Face Integration

[Hugging Face Transformers](https://github.com/huggingface/transformers) provides the simplest way to use these models. All the Chinese-BERT-wwm models are available through the Hugging Face model hub.

### Loading Models from Hugging Face

```python
from transformers import BertTokenizer, BertModel

# Load tokenizer and model
tokenizer = BertTokenizer.from_pretrained("MODEL_NAME")
model = BertModel.from_pretrained("MODEL_NAME")
```

Replace `MODEL_NAME` with the appropriate model identifier from the table below:

| Model | Hugging Face Model Name |
|-------|-------------------------|
| BERT-wwm | hfl/chinese-bert-wwm |
| BERT-wwm-ext | hfl/chinese-bert-wwm-ext |
| RoBERTa-wwm-ext | hfl/chinese-roberta-wwm-ext |
| RoBERTa-wwm-ext-large | hfl/chinese-roberta-wwm-ext-large |
| RBT3 | hfl/rbt3 |
| RBTL3 | hfl/rbtl3 |

**Important Note**: Even though some model names contain "RoBERTa", always use `BertTokenizer` and `BertModel` to load these models, not `RobertaTokenizer` or `RobertaModel`.

### Using Models for Downstream Tasks

```python
from transformers import BertTokenizer, BertForSequenceClassification
import torch

# Load tokenizer and model for sequence classification
tokenizer = BertTokenizer.from_pretrained("hfl/chinese-bert-wwm-ext")
model = BertForSequenceClassification.from_pretrained("hfl/chinese-bert-wwm-ext", num_labels=2)

# Encode text
inputs = tokenizer("这是一个测试句子", return_tensors="pt")

# Forward pass
outputs = model(**inputs)
logits = outputs.logits
predicted_class = torch.argmax(logits, dim=1).item()
```

Sources: [README.md:162-181]()

## PaddleHub Integration

[PaddleHub](https://github.com/PaddlePaddle/PaddleHub) is another option for using these pre-trained models, particularly if you're working within the PaddlePaddle ecosystem.

### Loading Models from PaddleHub

```python
import paddlehub as hub

# Load model
module = hub.Module(name="MODULE_NAME")
```

Replace `MODULE_NAME` with the appropriate module name from the table below:

| Model | PaddleHub Module Name |
|-------|----------------------|
| BERT-wwm | chinese-bert-wwm |
| BERT-wwm-ext | chinese-bert-wwm-ext |
| RoBERTa-wwm-ext | chinese-roberta-wwm-ext |
| RoBERTa-wwm-ext-large | chinese-roberta-wwm-ext-large |
| RBT3 | rbt3 |
| RBTL3 | rbtl3 |

### Example: Text Classification with PaddleHub

```python
import paddlehub as hub
from paddlehub.datasets import ChnSentiCorp

# Load data
dataset = ChnSentiCorp()
train_set = dataset.get_train_examples()
dev_set = dataset.get_dev_examples()
test_set = dataset.get_test_examples()

# Load model
module = hub.Module(name="chinese-bert-wwm-ext")

# Create task
classifier = hub.TextClassifierTask(
    data_reader=hub.reader.ClassifyReader(
        dataset=dataset,
        vocab_path=module.get_vocab_path(),
        max_seq_len=128),
    feature=hub.BertTextFeature(
        dataset=dataset,
        vocab_path=module.get_vocab_path(),
        max_seq_len=128),
    num_classes=dataset.num_labels,
    config=hub.RunConfig(
        use_cuda=True,
        num_epoch=3,
        batch_size=32,
        strategy=hub.AdamWeightDecayStrategy(
            learning_rate=5e-5,
            weight_decay=0.01,
            warmup_proportion=0.1,
            lr_scheduler="linear_decay")))

# Fine-tune and evaluate
classifier.finetune_and_eval()
```

Sources: [README.md:183-201]()

## Direct Download and Manual Integration

You can also download the pre-trained models directly and integrate them manually into your projects.

### Download Links

Models are available through Google Drive and Baidu Pan:

| Model | Google Drive | Baidu Pan |
|-------|-------------|-----------|
| BERT-wwm | [TensorFlow](https://drive.google.com/open?id=1RoTQsXp2hkQ1gSRVylRIJfQxJUgkfJMW) [PyTorch](https://drive.google.com/open?id=1AQitrjbvCWc51SYiLN-cJq4e0WiNN4KY) | [TensorFlow (pw:qfh8)](https://pan.baidu.com/s/1HDdDXiYxGT5ub5OeO7qdWw?pwd=qfh8) |
| BERT-wwm-ext | [TensorFlow](https://drive.google.com/open?id=1buMLEjdtrXE2c4G1rpsNGWEx7lUQ0RHi) [PyTorch](https://drive.google.com/open?id=1iNeYFhCBJWeUsIlnW_2K6SMwXkM4gLb_) | [TensorFlow (pw:wgnt)](https://pan.baidu.com/s/1x-jIw1X2yNYHGak2yiq4RQ?pwd=wgnt) |
| RoBERTa-wwm-ext | [TensorFlow](https://drive.google.com/open?id=1jMAKIJmPn7kADgD3yQZhpsqM-IRM1qZt) [PyTorch](https://drive.google.com/open?id=1eHM3l4fMo6DsQYGmey7UZGiTmQquHw25) | [TensorFlow (pw:vybq)](https://pan.baidu.com/s/1oR0cgSXE3Nz6dESxr98qVA?pwd=vybq) |
| RoBERTa-wwm-ext-large | [TensorFlow](https://drive.google.com/open?id=1dtad0FFzG11CBsawu8hvwwzU2R0FDI94) [PyTorch](https://drive.google.com/open?id=1-2vEZfIFCdM1-vJ3GD6DlSyKT4eVXMKq) | [TensorFlow (pw:dqqe)](https://pan.baidu.com/s/1F68xzCLWEonTEVP7HQ0Ciw?pwd=dqqe) |
| RBT3 | [TensorFlow](https://drive.google.com/open?id=1-rvV0nBDvRCASbRz8M9Decc3_8Aw-2yi) [PyTorch](https://drive.google.com/open?id=1_LqmIxm8Nz1Abvlqb8QFZaxYo-TInOed) | [TensorFlow (pw:5a57)](https://pan.baidu.com/s/1AnapwWj1YBZ_4E6AAtj2lg?pwd=5a57) |
| RBTL3 | [TensorFlow](https://drive.google.com/open?id=1Jzn1hYwmv0kXkfTeIvNT61Rn1IbRc-o8) [PyTorch](https://drive.google.com/open?id=1qs5OasLXXjOnR2XuGUh12NanUl0pkjEv) | [TensorFlow (pw:s6cu)](https://pan.baidu.com/s/1vV9ClBMbsSpt8wUpfQz62Q?pwd=s6cu) |

### Model Package Structure

After downloading and unzipping, you'll find the following structure for TensorFlow models:

```
chinese_wwm_L-12_H-768_A-12.zip
    |- bert_model.ckpt      # Model weights
    |- bert_model.meta      # Model meta information
    |- bert_model.index     # Model index information
    |- bert_config.json     # Model configuration
    |- vocab.txt            # Vocabulary file
```

For PyTorch models:

```
chinese_wwm_pytorch.zip
    |- pytorch_model.bin    # Model weights
    |- bert_config.json     # Model configuration
    |- vocab.txt            # Vocabulary file
```

### Manual Integration with TensorFlow 1.x

```python
import tensorflow as tf
import modeling
import tokenization

# Configuration
bert_config_file = "path_to_model/bert_config.json"
vocab_file = "path_to_model/vocab.txt"
init_checkpoint = "path_to_model/bert_model.ckpt"
max_seq_length = 128
do_lower_case = True

# Create tokenizer
tokenizer = tokenization.FullTokenizer(
    vocab_file=vocab_file, do_lower_case=do_lower_case)

# Create model
bert_config = modeling.BertConfig.from_json_file(bert_config_file)
model = modeling.BertModel(
    config=bert_config,
    is_training=False,
    input_ids=input_ids,  # Your input tensor
    input_mask=input_mask,  # Your input mask tensor
    token_type_ids=segment_ids,  # Your segment ids tensor
    use_one_hot_embeddings=False)

# Restore checkpoint
tvars = tf.trainable_variables()
(assignment_map, initialized_variable_names) = modeling.get_assignment_map_from_checkpoint(
    tvars, init_checkpoint)
tf.train.init_from_checkpoint(init_checkpoint, assignment_map)
```

Sources: [README.md:147-159](), [README.md:126-138]()

## Model Architecture Mapping to Code

The following diagram illustrates how the conceptual model architecture maps to the actual code components:

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        WWM["Whole Word Masking"]
        BERT_BASE["BERT Base Architecture"]
        ROBERTA["RoBERTa Improvements"]
        CHINESE_TEXT["Chinese Text Processing"]
    end

    subgraph "Code Entity Space"
        TOKENIZER["BertTokenizer"]
        CONFIG["BertConfig"]
        MODEL["BertModel"]
        VOCABULARY["vocab.txt"]
        WEIGHTS["bert_model.ckpt/pytorch_model.bin"]
    end

    WWM --> TOKENIZER
    CHINESE_TEXT --> VOCABULARY
    BERT_BASE --> CONFIG
    BERT_BASE --> MODEL
    ROBERTA --> MODEL
    
    TOKENIZER --> PREPROC["tokenizer.tokenize(text)"]
    VOCABULARY --> VOCAB_MAP["token_to_id mapping"]
    CONFIG --> MODEL_PARAMS["hidden_size: 768\nlayers: 12\nattention_heads: 12"]
    MODEL --> ENCODER["self.encoder = BertEncoder(config)"]
    MODEL --> POOLER["self.pooler = BertPooler(config)"]
```

Sources: [README.md:88-101](), [README.md:162-170]()

## Integration Path Workflow

This diagram shows the workflow from model selection to integration and final application:

```mermaid
flowchart LR
    subgraph "Model Selection"
        direction TB
        MODEL_CHOICE["Choose Model"]
        SIZE_CHOICE["Consider Size Requirements"]
        DOMAIN_CHOICE["Consider Domain"]
    end

    subgraph "Integration Method"
        direction TB
        HF_CHOICE["Hugging Face API"]
        PH_CHOICE["PaddleHub API"]
        DIRECT_CHOICE["Manual Integration"]
    end

    subgraph "Implementation"
        direction TB
        TOKENIZE["1. Tokenize Input"]
        FORWARD["2. Forward Pass"]
        FINETUNE["3. Fine-tune (Optional)"]
        DEPLOY["4. Deploy Model"]
    end

    MODEL_CHOICE --> HF_CHOICE
    MODEL_CHOICE --> PH_CHOICE
    MODEL_CHOICE --> DIRECT_CHOICE
    SIZE_CHOICE --> HF_CHOICE
    SIZE_CHOICE --> PH_CHOICE
    SIZE_CHOICE --> DIRECT_CHOICE
    DOMAIN_CHOICE --> HF_CHOICE
    DOMAIN_CHOICE --> PH_CHOICE
    DOMAIN_CHOICE --> DIRECT_CHOICE

    HF_CHOICE --> TOKENIZE
    PH_CHOICE --> TOKENIZE
    DIRECT_CHOICE --> TOKENIZE
    
    TOKENIZE --> FORWARD
    FORWARD --> FINETUNE
    FINETUNE --> DEPLOY
```

Sources: [README.md:409-417]()

## Integration Best Practices

1. **Model Selection Guidelines**:
   - For standard NLP tasks, the base models (BERT-wwm, BERT-wwm-ext, RoBERTa-wwm-ext) are recommended
   - For higher performance requirements, use RoBERTa-wwm-ext-large
   - For resource-constrained environments, consider the smaller models (RBT3, RBTL3)
   - For formal text (news, academic papers), BERT-wwm/-ext perform better
   - For casual text (social media, comments), RoBERTa-based models may work better

2. **Hyperparameter Settings**:
   | Model | Learning Rate Range |
   |-------|---------------------|
   | BERT-wwm (all variants) | 2e-5 to 4e-5 |
   | RoBERTa-wwm (all variants) | 2e-5 to 4e-5 |

3. **Recommendations for Traditional Chinese**:
   - Use BERT-wwm or BERT-wwm-ext for traditional Chinese text
   - Avoid using other models which may not handle traditional Chinese characters well

4. **Domain-Specific Tasks**:
   - If your domain differs significantly from the pre-training data, consider further pre-training on domain-specific text before fine-tuning
   - Batch size significantly affects performance; use the largest batch size your hardware supports

Sources: [README.md:409-417](), [README.md:232-242]()

## Troubleshooting Common Issues

1. **Model Loading Issues**:
   - All the models should be loaded using `BertTokenizer` and `BertModel` (for RoBERTa-based models as well)
   - Common error: using `RobertaTokenizer` for RoBERTa-based models

2. **Performance Issues**:
   - Decreasing batch size can significantly reduce performance
   - Learning rate is crucial - start with recommended rates and fine-tune
   - For long text processing, BERT-wwm and BERT-wwm-ext typically perform better

3. **Memory Management**:
   - For resource-constrained environments, consider:
     - Using smaller models (RBT3/RBTL3)
     - Reducing batch size
     - Using gradient accumulation
     - Setting `no_cuda=True` for CPU-only operation with Transformers

Sources: [README.md:429-447]()

## Version Compatibility

| Framework | Recommended Version | Compatibility Notes |
|-----------|---------------------|---------------------|
| TensorFlow | 1.x, 2.x | All models are compatible with TF 1.x and 2.x since Jan 2021 |
| PyTorch | 1.0+ | All PyTorch models are maintained through Hugging Face |
| Hugging Face Transformers | 3.0.0+ | Recommended for easiest integration |
| PaddleHub | 1.8.0+ | For PaddlePaddle integration |

Sources: [README.md:49-50]()

This comprehensive guide should help you successfully integrate and use any of the Chinese BERT-wwm models in your applications. For more detailed information on model performance across various Chinese NLP tasks, please refer to the [Performance Evaluation](#6) page.

---

