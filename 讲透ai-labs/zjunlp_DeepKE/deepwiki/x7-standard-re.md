<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/DeepKE · extra page Standard RE · fetched 2026-11-19 -->

# Standard RE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/ae/standard/README.md](example/ae/standard/README.md)
- [example/ae/standard/README_CN.md](example/ae/standard/README_CN.md)
- [example/ae/standard/conf/model/lm.yaml](example/ae/standard/conf/model/lm.yaml)
- [example/ner/standard/README.md](example/ner/standard/README.md)
- [example/ner/standard/README_CN.md](example/ner/standard/README_CN.md)
- [example/ner/standard/w2ner/README.md](example/ner/standard/w2ner/README.md)
- [example/ner/standard/w2ner/README_CN.md](example/ner/standard/w2ner/README_CN.md)
- [example/re/prepare-data/README.md](example/re/prepare-data/README.md)
- [example/re/prepare-data/README_CN.md](example/re/prepare-data/README_CN.md)
- [example/re/prepare-data/ds_label_data.py](example/re/prepare-data/ds_label_data.py)
- [example/re/standard/README.md](example/re/standard/README.md)
- [example/re/standard/README_CN.md](example/re/standard/README_CN.md)
- [example/re/standard/conf/model/lm.yaml](example/re/standard/conf/model/lm.yaml)

</details>



## Purpose and Scope

This document details the Standard Relation Extraction (RE) module of DeepKE, which is designed for extracting relationships between entities in text using supervised learning approaches. This module supports multiple neural network architectures and works with structured training data in a standard supervised learning paradigm.

For few-shot relation extraction with limited labeled data, see [Few-Shot RE](#5.2.2). For document-level relation extraction that captures relationships across longer texts, see [Document-level RE](#5.2.3). For extraction using both text and images, see [Multimodal RE](#5.2.4).

## Architecture Overview

The Standard RE module provides an end-to-end pipeline for relation extraction tasks, from data preprocessing to model training and inference. It supports various neural network architectures and can be configured through YAML files.

### Relation Extraction Workflow

```mermaid
flowchart LR
    subgraph "Standard RE Pipeline"
        Data[("Input Data\n(CSV/JSON/XLSX)")] --> Preprocessing["DataProcessor\nTokenization/Entity Marking"]
        Preprocessing --> |"Processed Data"| Training["ModelTrainer\n(run.py)"]
        Preprocessing --> |"Processed Data"| Inference["ModelPredictor\n(predict.py)"]
        Training --> Models[("Trained Models\n(checkpoints/)")]
        Models --> Inference
        Inference --> Results["Extracted Relations"]
    end
    
    subgraph "Model Options"
        CNN["CNN"] --> Training
        RNN["BiLSTM"] --> Training
        Capsule["Capsule Network"] --> Training
        GCN["GCN"] --> Training
        Transformer["Transformer"] --> Training
        BERT["Pre-trained LM\n(BERT)"] --> Training
    end
```

Sources: [example/re/standard/README.md:68-76](), [example/re/standard/README_CN.md:51-63]()

### Data Processing and Model Architecture

```mermaid
flowchart TB
    subgraph "Input Data Structure"
        sentence["Sentence Text"] 
        head_entity["Head Entity"]
        tail_entity["Tail Entity"]
        relation["Relation Label"]
    end
    
    subgraph "Data Processing"
        tokenize["Tokenize Text"]
        mark_entities["Mark Entity Positions"]
        encode["Convert to Model Inputs"]
    end
    
    subgraph "Model Architecture"
        embedding["Word/Token Embeddings"]
        encoder["Encoder Layer\n(CNN/RNN/BERT/etc)"]
        classifier["Relation Classifier"]
    end
    
    sentence & head_entity & tail_entity --> tokenize
    tokenize --> mark_entities
    mark_entities --> encode
    encode --> embedding
    embedding --> encoder
    encoder --> classifier
    classifier --> prediction["Relation Prediction"]
```

Sources: [example/re/standard/README.md:69-75](), [example/re/standard/README_CN.md:52-62]()

## Supported Models

The Standard RE module includes multiple model architectures for relation extraction tasks:

| Model | Description | Key Features |
|-------|-------------|-------------|
| CNN | Convolutional Neural Network | Fast training, captures local patterns |
| RNN | Recurrent Neural Network | Captures sequential information |
| Capsule | Capsule Network | Better handling of spatial hierarchies |
| GCN | Graph Convolutional Network | Leverages dependency parse tree information |
| Transformer | Self-attention based model | Captures long-range dependencies |
| BERT | Pre-trained language model | Leverages contextual representations |

Each model can be selected and configured through the configuration files in the `conf` folder.

Sources: [example/re/standard/README.md:68-76](), [example/re/standard/README_CN.md:51-63]()

## Data Format and Preparation

### Supported Data Formats

The module supports three data formats:
- JSON
- CSV
- XLSX

### Data Structure

Each entry in the dataset should contain:
- A sentence
- A head entity
- A tail entity
- A relation label

### Data Files

Standard dataset structure requires:
- `train.csv`: Training dataset
- `valid.csv`: Validation dataset
- `test.csv`: Test dataset
- `relation.csv`: Relation type definitions

### Data Labeling with Distant Supervision

For cases where only sentences and entity pairs are available without relation labels, DeepKE provides a distant supervision based relation labeling tool:

```mermaid
flowchart LR
    subgraph "Distant Supervision Labeling Process"
        source["Source Data\n(Sentences + Entity Pairs)"] --> matching["Entity Pair Matching"]
        triples["Knowledge Base Triples"] --> matching
        matching --> labeled["Labeled Data"]
        labeled --> split["Train/Dev/Test Split"]
        split --> output["Output Files\n(JSON format)"]
    end
```

The labeling tool matches entity pairs in your sentences against a knowledge base of triples (head, tail, relation) to automatically assign relation labels.

Sources: [example/re/prepare-data/README.md:5-153](), [example/re/prepare-data/README_CN.md:5-152](), [example/re/prepare-data/ds_label_data.py:1-63]()

## Configuration System

The Standard RE module uses a configuration system based on YAML files to control model parameters, training settings, and prediction options.

### Configuration Files Structure

```mermaid
flowchart TD
    root["conf/"] --> model_dir["model/"]
    root --> train["train.yaml"]
    root --> predict["predict.yaml"]
    root --> config["config.yaml"]
    
    model_dir --> cnn["cnn.yaml"]
    model_dir --> rnn["rnn.yaml"]
    model_dir --> lm["lm.yaml"]
    model_dir --> capsule["capsule.yaml"]
    model_dir --> gcn["gcn.yaml"]
    model_dir --> transformer["transformer.yaml"]
```

### Key Configuration Parameters

| Config File | Parameter | Description |
|-------------|-----------|-------------|
| model/*.yaml | model_name | Name of the model architecture |
| lm.yaml | lm_file | Path or name of pre-trained language model |
| lm.yaml | num_hidden_layers | Number of transformer layers to use |
| train.yaml | learning_rate | Learning rate for optimization |
| train.yaml | batch_size | Batch size for training |
| train.yaml | epochs | Number of training epochs |
| train.yaml | use_multi_gpu | Whether to use multiple GPUs for training |
| train.yaml | gpu_ids | IDs of GPUs to use, comma-separated |
| predict.yaml | fp | Path to the trained model for prediction |

Sources: [example/re/standard/conf/model/lm.yaml:1-21]()

## Training Process

### Setting Up Training

1. Clone the repository:
   ```bash
   git clone https://github.com/zjunlp/DeepKE.git
   cd DeepKE/example/re/standard
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Download the dataset:
   ```bash
   wget 120.27.214.45/Data/re/standard/data.tar.gz
   tar -xzvf data.tar.gz
   ```

### Running Training

To start training, run:
```bash
python run.py
```

Training logs are saved in the `logs` folder, and model checkpoints are saved in the `checkpoints` folder.

### Multi-GPU Training

The Standard RE module supports multi-GPU training. To enable it:
1. Set `use_multi_gpu` to `True` in `train.yaml`
2. Configure `gpu_ids` with comma-separated GPU indices

The first GPU listed will be the main computation device and requires slightly more memory.

Sources: [example/re/standard/README.md:21-59](), [example/re/standard/README_CN.md:20-49]()

## Inference Process

### Setting Up Prediction

1. Edit `conf/predict.yaml` to specify the path to the trained model checkpoint
2. Ensure you're using the absolute path to the model file, such as `xxx/checkpoints/2019-12-03_17-35-30/cnn_epoch21.pth`

### Running Prediction

To make predictions, run:
```bash
python predict.py
```

Sources: [example/re/standard/README.md:60-66](), [example/re/standard/README_CN.md:48-49]()

## Model Details and Implementation

### Language Model Integration

When using pre-trained language models like BERT, the Standard RE module offers several configuration options:

```yaml
model_name: lm
lm_file: 'bert-base-chinese'  # Path or name of pre-trained model
num_hidden_layers: 1  # Number of transformer layers to use

# BiLSTM parameters when combined with language model
type_rnn: 'LSTM'
input_size: 768  # Size of BERT embeddings
hidden_size: 100
num_layers: 1
dropout: 0.3
bidirectional: True
```

For smaller datasets, reducing the number of transformer layers may improve convergence and performance.

Sources: [example/re/standard/conf/model/lm.yaml:1-21]()

### GCN Model for Dependency Parsing

The GCN model is based on the paper ["Graph Convolution over Pruned Dependency Trees Improves Relation Extraction"](https://aclanthology.org/D18-1244.pdf). It leverages dependency parsing information to better capture the structural relationships between entities.

```mermaid
flowchart TB
    subgraph "GCN Model Architecture"
        input["Input Sentence"] --> parsing["Dependency Parsing"]
        parsing --> tree["Dependency Tree"]
        tree --> pruning["Tree Pruning"]
        pruning --> gcn["Graph Convolution"]
        gcn --> features["Entity Representations"]
        features --> classifier["Relation Classifier"]
    end
```

The GCN model:
1. Parses the dependency structure of the input sentence
2. Prunes the dependency tree to focus on relevant paths
3. Applies graph convolution operations to capture structural information
4. Generates entity representations informed by syntactic structure
5. Classifies the relation between entities

Sources: [example/re/standard/README.md:73-74](), [example/re/standard/README_CN.md:58-59]()

## Comparison with Other RE Modules

The Standard RE module differs from other relation extraction approaches in DeepKE in several ways:

| Module | Learning Paradigm | Key Features | Use Case |
|--------|------------------|--------------|----------|
| Standard RE | Full supervision | Multiple model architectures<br>Traditional and pre-trained models | When you have sufficient labeled data |
| Few-Shot RE | Few-shot learning | Knowledge-aware prompt tuning<br>KnowPrompt methodology | When labeled data is limited |
| Document-level RE | Full supervision | Cross-sentence relation extraction<br>Document-level context | When relations span across sentences |
| Multimodal RE | Full supervision | Text-image fusion<br>IFAformer architecture | When you have both text and image data |

This module is most suitable for scenarios with sufficient labeled training data and where relations exist within single sentences.

Sources: [example/re/standard/README.md:1-85](), [example/re/standard/README_CN.md:1-72]()

## Related Modules and Extensions

The Standard RE module is part of DeepKE's broader knowledge extraction framework, which includes:

- **Named Entity Recognition (NER)**: Identifies entities in text that can be used for relation extraction
- **Attribute Extraction (AE)**: Extracts attributes of entities
- **Triple Extraction**: Joint extraction of entities and relations in a single pass
- **LLM-based Knowledge Extraction**: Newer approaches using large language models

For attribute extraction, which shares similar model architectures with relation extraction, see [Standard AE](#5.3).

Sources: Content derived from the high-level diagrams provided in the prompt

---

