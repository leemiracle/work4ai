<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/DeepKE · extra page Few-Shot NER · fetched 2026-11-19 -->

# Few-Shot NER

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/ner/few-shot/README.md](example/ner/few-shot/README.md)
- [example/ner/few-shot/README_CN.md](example/ner/few-shot/README_CN.md)
- [example/ner/few-shot/conf/train/few_shot_cn.yaml](example/ner/few-shot/conf/train/few_shot_cn.yaml)
- [example/ner/few-shot/predict.py](example/ner/few-shot/predict.py)
- [example/ner/few-shot/run.py](example/ner/few-shot/run.py)
- [src/deepke/name_entity_re/few_shot/__init__.py](src/deepke/name_entity_re/few_shot/__init__.py)
- [src/deepke/name_entity_re/few_shot/models/model.py](src/deepke/name_entity_re/few_shot/models/model.py)
- [src/deepke/name_entity_re/few_shot/models/modeling_bart.py](src/deepke/name_entity_re/few_shot/models/modeling_bart.py)
- [src/deepke/name_entity_re/few_shot/module/datasets.py](src/deepke/name_entity_re/few_shot/module/datasets.py)
- [src/deepke/name_entity_re/few_shot/module/mapping_type.py](src/deepke/name_entity_re/few_shot/module/mapping_type.py)
- [src/deepke/name_entity_re/few_shot/module/metrics.py](src/deepke/name_entity_re/few_shot/module/metrics.py)
- [src/deepke/name_entity_re/few_shot/module/train.py](src/deepke/name_entity_re/few_shot/module/train.py)
- [src/deepke/name_entity_re/few_shot/utils/__init__.py](src/deepke/name_entity_re/few_shot/utils/__init__.py)
- [src/deepke/name_entity_re/few_shot/utils/util.py](src/deepke/name_entity_re/few_shot/utils/util.py)
- [src/deepke/name_entity_re/standard/__init__.py](src/deepke/name_entity_re/standard/__init__.py)

</details>



## Purpose and Scope

The Few-Shot NER module in DeepKE provides a lightweight tuning paradigm for Named Entity Recognition (NER) in scenarios with limited labeled data. This implementation is based on the LightNER approach, which uses a prompt-based method to effectively recognize entities with as few as 10-50 examples per entity type.

This page covers the model architecture, data processing, training methodology, and usage of the Few-Shot NER component in DeepKE. For standard supervised NER with abundant training data, see [Standard NER](#5.1.1), and for NER that leverages both text and image inputs, see [Multimodal NER](#5.1.3).

## Architecture Overview

The Few-Shot NER system is built around LightNER, a model that adapts a pre-trained sequence-to-sequence model (BART) for entity recognition tasks through lightweight tuning with pluggable prompts.

### LightNER Model Architecture

```mermaid
graph TD
    subgraph "LightNER Architecture"
        Input["Input Text"] --> EMB["BART Embeddings"]
        EMB --> ENC["PromptBartEncoder"]
        
        PP["Prompt Parameters"] --> EPE["Encoder Prompt Embedding"]
        PP --> DPE["Decoder Prompt Embedding"]
        PP --> CPE["Cross-Attention Prompt Embedding"]
        
        EPE --> EPM["Encoder Prompt MLP"]
        DPE --> DPM["Decoder Prompt MLP"]
        CPE --> CPM["Cross-Attention MLP"]
        
        EPM --> ENC
        ENC --> CH["Contextual Hidden States"]
        CH --> DEC["PromptBartDecoder"]
        
        DPM --> DEC
        CPM --> DEC
        
        DEC --> OUT["Output Probabilities"]
        OUT --> ES["Entity Spans"]
    end
```

Sources:
- [src/deepke/name_entity_re/few_shot/models/model.py:208-316]
- [example/ner/few-shot/README.md:8-13]

### Data Processing Pipeline

```mermaid
flowchart LR
    subgraph "Data Processing Pipeline"
        Raw["Raw Text with BIO Tags"] --> Processor["ConllNERProcessor"]
        Processor --> AddTags["Add Special Entity Tags to Tokenizer"]
        AddTags --> Dataset["ConllNERDataset"]
        Dataset --> Loader["DataLoader"]
        Loader --> Model["PromptBartModel"]
        Model --> Metric["Seq2SeqSpanMetric"]
        Metric --> Entities["Named Entities"]
    end
```

Sources:
- [src/deepke/name_entity_re/few_shot/module/datasets.py:14-185]
- [example/ner/few-shot/run.py:94-110]

## Core Components

### PromptBartModel

The `PromptBartModel` is the central component that handles the prompt-tuning approach:

```mermaid
classDiagram
    class PromptBartModel {
        +tokenizer
        +label_ids
        +use_prompt: bool
        +prompt_len: int
        +prompt_dim: int
        +prompt_encoder: PromptBartEncoder
        +prompt_decoder: PromptBartDecoder
        +encoder_prompt_embed: Embedding
        +decoder_prompt_embed: Embedding
        +prompt_cross_embed: Embedding
        +forward(src_tokens, tgt_tokens, src_seq_len, first)
        +generator(src_tokens, src_seq_len, first)
        +get_prompt(batch_size)
    }
    
    class PromptBartEncoder {
        +bart_encoder
        +forward(src_tokens, attention_mask, past_key_values)
    }
    
    class PromptBartDecoder {
        +bart_decoder
        +pad_token_id
        +label_ids
        +use_prompt
        +prompt_len
        +forward(tgt_tokens, prompt_state)
        +decode(tokens, state)
    }
    
    class PromptGeneratorModel {
        +prompt_model
        +decoder
        +generate_func
        +forward(src_tokens, tgt_tokens, src_seq_len, first)
        +predict(src_tokens, src_seq_len, first)
    }
    
    PromptBartModel --> PromptBartEncoder
    PromptBartModel --> PromptBartDecoder
    PromptGeneratorModel --> PromptBartModel
```

Sources:
- [src/deepke/name_entity_re/few_shot/models/model.py:208-421]

The key functionality includes:

1. **Prompt Generation** - Creates learnable prompt embeddings for encoder, decoder, and cross-attention
2. **Encoder-Decoder Architecture** - Adapts BART for sequence-to-sequence NER
3. **Entity Span Prediction** - Outputs entity spans encoded with special tokens

### Entity Representation

Entities are represented using special tokens like `<<organization>>` for easier recognition by the model:

```
Original Text: "EU rejects German call to boycott British lamb."
Entity Tags: ['B-ORG', 'O', 'B-MISC', 'O', 'O', 'O', 'B-MISC', 'O', 'O']
Processed Target: [BOS, <<organization>>, word_id(EU), <<misc>>, word_id(German), EOS]
```

The model generates these special tokens followed by entity word IDs, which are then converted back to BIO tags.

Sources:
- [src/deepke/name_entity_re/few_shot/utils/util.py:85-141]
- [src/deepke/name_entity_re/few_shot/module/datasets.py:159-186]

## Supported Datasets and Entity Types

The Few-Shot NER system supports multiple datasets with different entity types:

| Dataset | Entity Types | Few-shot Configurations |
|---------|-------------|------------------------|
| CoNLL2003 | Location, Person, Organization, Miscellaneous | Full dataset or few-shot |
| MIT-Movie | Genre, Actor, Year, Title, Rating, Director, etc. | 10, 20, 50, 100, 200, 500 shot |
| MIT-Restaurant | Location, Cuisine, Amenity, Restaurant Name, etc. | 10, 20, 50, 100, 200, 500 shot |
| ATIS | Flight-related entities (locations, dates, times) | 10, 20, 50, 100, 200, 500 shot |
| CLUENER (Chinese) | Scene, Address, Book, Name, Company, etc. | 10, 20, 50, 100, 200, 500 shot |

Sources:
- [example/ner/few-shot/run.py:46-69]
- [src/deepke/name_entity_re/few_shot/module/mapping_type.py:1-124]

## Training Process

The training flow in the Few-Shot NER system:

```mermaid
sequenceDiagram
    participant Config as Hydra Configuration
    participant Processor as ConllNERProcessor
    participant Dataset as ConllNERDataset
    participant Loader as DataLoader
    participant Model as PromptBartModel
    participant Generator as PromptGeneratorModel
    participant Trainer as Trainer
    participant Metrics as Seq2SeqSpanMetric
    
    Config->>Processor: Load configuration
    Processor->>Processor: Add entity tags to tokenizer
    Processor->>Dataset: Process data
    Dataset->>Loader: Create batches
    Loader->>Trainer: Feed data batches
    Trainer->>Model: Forward pass
    Model->>Trainer: Return logits
    Trainer->>Trainer: Compute loss
    Trainer->>Model: Backpropagate
    Model->>Generator: Generate predictions
    Generator->>Metrics: Evaluate predictions
    Metrics->>Trainer: Report F1, precision, recall
    Trainer->>Model: Save best checkpoint
```

Sources:
- [src/deepke/name_entity_re/few_shot/module/train.py:7-207]
- [example/ner/few-shot/run.py:71-115]

## Usage Guide

### Data Preparation

First, download and extract the dataset:

```bash
wget 120.27.214.45/Data/ner/few_shot/data.tar.gz
tar -xzvf data.tar.gz
```

The datasets are stored in the `data` directory, which includes:

- **CoNLL2003**: `train.txt`, `valid.txt`, `test.txt`, `indomain-train.txt`
- **MIT-movie, MIT-restaurant, ATIS**: `k-shot-train.txt` (k=10,20,50,100,200,500), `test.txt`

Sources:
- [example/ner/few-shot/README.md:38-59]

### Training

Parameters, model paths, and configurations for training are in the `conf` folder.

For standard training on CoNLL2003:
```bash
python run.py
```

For few-shot training:
```bash
python run.py +train=few_shot
```

For Chinese few-shot training:
```bash
python run.py +train=few_shot_cn
```

Key configuration parameters (from `few_shot_cn.yaml`):

| Parameter | Description | Example Value |
|-----------|-------------|--------------|
| bart_name | BART model name/path | "bart-large-chinese" |
| use_prompt | Whether to use prompt tuning | True |
| prompt_len | Number of prompt tokens | 10 |
| prompt_dim | Dimension of prompt projections | 800 |
| batch_size | Batch size for training | 5 |
| learning_rate | Learning rate | 5e-5 |
| num_epochs | Number of training epochs | 45 |
| freeze_plm | Whether to freeze pretrained LM | True |

Sources:
- [example/ner/few-shot/README.md:60-87]
- [example/ner/few-shot/conf/train/few_shot_cn.yaml:1-26]

### Prediction

For prediction with a trained model:

1. Add `- predict` in `config.yaml`
2. Modify `load_path` and `write_path` in `predict.yaml`
3. Run:
```bash
python predict.py
```

Sources:
- [example/ner/few-shot/README.md:89-97]
- [example/ner/few-shot/predict.py:70-102]

## Evaluation Metrics

The system evaluates performance using:

- **Precision**: Ratio of correctly identified entities to all predicted entities
- **Recall**: Ratio of correctly identified entities to all actual entities
- **F1 Score**: Harmonic mean of precision and recall
- **Exact Match (EM)**: Percentage of exactly matching predictions

Evaluation is handled by the `Seq2SeqSpanMetric` class, which computes true positives, false positives, and false negatives at the entity level.

Sources:
- [src/deepke/name_entity_re/few_shot/module/metrics.py:4-111]
- [src/deepke/name_entity_re/few_shot/module/train.py:95-125]

## Integration with DeepKE

The Few-Shot NER component integrates with the broader DeepKE framework:

```mermaid
graph TD
    subgraph "DeepKE NER Framework"
        NER["Named Entity Recognition"]
        
        NER --> StandardNER["Standard NER"]
        NER --> FewShotNER["Few-Shot NER (LightNER)"]
        NER --> MultimodalNER["Multimodal NER"]
        
        FewShotNER --> PromptBart["PromptBartModel"]
        PromptBart --> Datasets["Datasets (ConllNERDataset)"]
        Datasets --> Processor["Data Processor (ConllNERProcessor)"]
        PromptBart --> Generator["Model Generator (PromptGeneratorModel)"]
        Generator --> Trainer["Trainer"]
        Trainer --> Metrics["Metrics (Seq2SeqSpanMetric)"]
    end
```

Sources:
- [example/ner/few-shot/run.py:94-115]
- [example/ner/few-shot/README.md:7-14]

## Advanced Features

### Custom Tokenizer

If you need to customize your tokenizer (for example, `MBartTokenizer` for multilingual processing), you can modify the tokenizer implementation at [src/deepke/name_entity_re/few_shot/module/datasets.py:18]().

Sources:
- [example/ner/few-shot/README.md:99-103]

### Modifying Entity Types

You can define custom entity types by modifying the mapping dictionaries like `cluener2020_mapping`, `mit_movie_mapping`, etc., in [src/deepke/name_entity_re/few_shot/module/mapping_type.py]().

Sources:
- [src/deepke/name_entity_re/few_shot/module/mapping_type.py:1-124]

## Conclusion

The Few-Shot NER module in DeepKE provides an effective solution for named entity recognition in low-resource scenarios. By leveraging prompt-based learning with the LightNER approach and BART, it achieves strong performance with limited labeled examples.

For further details, refer to the paper [LightNER: A Lightweight Tuning Paradigm for Low-resource NER via Pluggable Prompting](https://aclanthology.org/2022.coling-1.209.pdf) and the follow-up work [One Model for All Domains: Collaborative Domain-Prefix Tuning for Cross-Domain NER](https://arxiv.org/abs/2301.10410).

Sources:
- [example/ner/few-shot/README.md:1-153]

---

