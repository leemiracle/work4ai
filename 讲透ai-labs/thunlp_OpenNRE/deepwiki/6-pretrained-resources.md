<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenNRE · page 6 Pretrained Resources · fetched 2026-11-19 -->

# Pretrained Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/download_fewrel.sh](benchmark/download_fewrel.sh)
- [benchmark/download_nyt10m.sh](benchmark/download_nyt10m.sh)
- [benchmark/download_semeval.sh](benchmark/download_semeval.sh)
- [benchmark/download_wiki20m.sh](benchmark/download_wiki20m.sh)
- [benchmark/download_wiki80.sh](benchmark/download_wiki80.sh)
- [opennre/__init__.py](opennre/__init__.py)
- [opennre/pretrain.py](opennre/pretrain.py)
- [pretrain/download_bert.sh](pretrain/download_bert.sh)
- [pretrain/download_glove.sh](pretrain/download_glove.sh)

</details>



## Overview

This document covers the pretrained resources available in OpenNRE, including benchmark datasets, pretrained word embeddings, language models, and pre-trained relation extraction models. It also explains how to download and use these resources within the OpenNRE framework.

OpenNRE provides a comprehensive set of functions for managing pretrained resources, making it easy to acquire, organize, and utilize various datasets and models for relation extraction tasks. For information about using these resources in training or inference, see [Usage Examples](#7).

## Resource Organization

OpenNRE organizes pretrained resources in a consistent directory structure, making it simple to locate and use them in your projects.

```mermaid
graph TD
    subgraph "File System Organization"
        Root["~/.opennre (default_root_path)"]
        Benchmark["benchmark/"]
        Pretrain["pretrain/"]
        
        Root --> Benchmark
        Root --> Pretrain
        
        Benchmark --> Wiki80["wiki80/"]
        Benchmark --> NYT10["nyt10/"]
        Benchmark --> NYT10M["nyt10m/"]
        Benchmark --> Wiki20M["wiki20m/"]
        Benchmark --> WikiDistant["wiki_distant/"]
        Benchmark --> SemEval["semeval/"]
        Benchmark --> TACRED["tacred/"]
        
        Pretrain --> Glove["glove/"]
        Pretrain --> BERT["bert-base-uncased/"]
        Pretrain --> NRE["nre/"]

        Wiki80 --> Wiki80Files["- wiki80_rel2id.json
                              - wiki80_train.txt
                              - wiki80_val.txt"]
        NYT10 --> NYT10Files["- nyt10_rel2id.json
                             - nyt10_train.txt 
                             - nyt10_test.txt"]
        
        Glove --> GloveFiles["- glove.6B.50d_mat.npy
                             - glove.6B.50d_word2id.json"]
        BERT --> BERTFiles["- config.json
                           - pytorch_model.bin
                           - vocab.txt"]
        NRE --> NREFiles["- wiki80_cnn_softmax.pth.tar
                         - wiki80_bert_softmax.pth.tar
                         - wiki80_bertentity_softmax.pth.tar
                         - tacred_bert_softmax.pth.tar
                         - tacred_bertentity_softmax.pth.tar"]
    end
```

Sources: [opennre/pretrain.py:11-19]()

## Available Resources

### Benchmark Datasets

OpenNRE provides access to several benchmark datasets for relation extraction:

| Dataset | Description | Files Included | Size |
|---------|-------------|----------------|------|
| Wiki80 | A dataset derived from FewRel with 80 relation types | rel2id.json, train.txt, val.txt | Medium |
| NYT10 | New York Times dataset with distant supervision | rel2id.json, train.txt, test.txt | Large |
| NYT10m | Modified version of NYT10 | rel2id.json, train.txt, test.txt, val.txt | Large |
| Wiki20m | Wikipedia-based dataset with distant supervision | rel2id.json, train.txt, test.txt, val.txt | Large |
| Wiki_distant | Distantly supervised Wikipedia dataset | rel2id.json, train.txt, test.txt, val.txt | Large |
| SemEval | SemEval-2010 Task 8 dataset | rel2id.json, train.txt, test.txt, val.txt | Small |
| TACRED | The TAC Relation Extraction Dataset | rel2id.json | Large |

**Note**: Due to copyright limitations, only the relation schema (rel2id.json) is provided for TACRED. Users need to download the actual data manually and convert it to OpenNRE format.

Sources: [opennre/pretrain.py:21-78](), [benchmark/download_wiki80.sh](), [benchmark/download_nyt10m.sh](), [benchmark/download_wiki20m.sh](), [benchmark/download_semeval.sh](), [benchmark/download_fewrel.sh]()

### Pretrained Word Embeddings and Language Models

OpenNRE provides functions to download and use the following pretrained embeddings and language models:

| Resource | Description | Files Included |
|----------|-------------|----------------|
| GloVe | 50-dimensional GloVe word embeddings | glove.6B.50d_mat.npy, glove.6B.50d_word2id.json |
| BERT Base Uncased | Pretrained BERT base uncased model | config.json, pytorch_model.bin, vocab.txt |

Sources: [opennre/pretrain.py:80-93](), [pretrain/download_glove.sh](), [pretrain/download_bert.sh]()

### Pretrained Relation Extraction Models

OpenNRE provides several pretrained relation extraction models:

| Model Name | Architecture | Dataset | Encoder Type |
|------------|--------------|---------|--------------|
| wiki80_cnn_softmax | CNN + Softmax | Wiki80 | CNN |
| wiki80_bert_softmax | BERT + Softmax | Wiki80 | BERT |
| wiki80_bertentity_softmax | BERT-Entity + Softmax | Wiki80 | BERT with entity markers |
| tacred_bert_softmax | BERT + Softmax | TACRED | BERT |
| tacred_bertentity_softmax | BERT-Entity + Softmax | TACRED | BERT with entity markers |

Sources: [opennre/pretrain.py:95-178]()

## Resource Management System

OpenNRE provides a straightforward API for downloading and managing resources. Below is a diagram showing the resource management workflow:

```mermaid
sequenceDiagram
    participant User
    participant download as "download(name, root_path)"
    participant dataset_download as "download_dataset()"
    participant embedding_download as "download_embeddings()"
    participant model_download as "download_pretrain()"
    participant get_model as "get_model(model_name)"
    participant FileSystem

    User->>download: download('wiki80')
    activate download
    download->>dataset_download: download_wiki80()
    activate dataset_download
    dataset_download->>FileSystem: Create directories if needed
    dataset_download->>FileSystem: Download dataset files
    deactivate dataset_download
    deactivate download

    User->>download: download('glove')
    activate download
    download->>embedding_download: download_glove()
    activate embedding_download
    embedding_download->>FileSystem: Download embedding files
    deactivate embedding_download
    deactivate download

    User->>download: download('bert_base_uncased')
    activate download
    download->>embedding_download: download_bert_base_uncased()
    activate embedding_download
    embedding_download->>FileSystem: Download model files
    deactivate embedding_download
    deactivate download

    User->>get_model: get_model('wiki80_bert_softmax')
    activate get_model
    get_model->>model_download: download_pretrain('wiki80_bert_softmax')
    get_model->>download: download('bert_base_uncased')
    get_model->>download: download('wiki80')
    get_model->>FileSystem: Load model files
    get_model->>User: Return initialized model
    deactivate get_model
```

Sources: [opennre/pretrain.py:95-178](), [opennre/pretrain.py:100-124]()

### The Download API

OpenNRE provides the `download()` function as the primary interface for downloading resources:

```python
opennre.download(name, root_path=default_root_path)
```

Where:
- `name`: The resource to download (e.g., 'wiki80', 'nyt10', 'glove', 'bert_base_uncased')
- `root_path`: (Optional) The directory to store downloaded resources (defaults to '~/.opennre')

Sources: [opennre/pretrain.py:100-124](), [opennre/__init__.py:5]()

### The Model Loading API

To load a pretrained model, use the `get_model()` function:

```python
model = opennre.get_model(model_name, root_path=default_root_path)
```

Where:
- `model_name`: The name of the pretrained model to load (e.g., 'wiki80_bert_softmax')
- `root_path`: (Optional) The directory where resources are stored (defaults to '~/.opennre')

This function:
1. Downloads the model checkpoint if not already present
2. Downloads any required dependencies (datasets, embeddings, etc.)
3. Constructs the appropriate encoder and model architecture
4. Loads the weights from the checkpoint
5. Returns the initialized model ready for inference

Sources: [opennre/pretrain.py:126-178](), [opennre/__init__.py:5]()

## Connecting Resources to Model Architecture

The following diagram shows how pretrained resources are integrated into the OpenNRE model architecture:

```mermaid
graph TD
    subgraph "Natural Language Space"
        Sentence["Input Sentence"]
        Entities["Entity Mentions"]
        Relations["Relation Types"]
    end

    subgraph "Pretrained Resources"
        WordEmbed["GloVe Word Embeddings
        (download_glove)"]
        LM["BERT Language Model
        (download_bert_base_uncased)"]
        RelSchema["Relation Schema
        (dataset_rel2id.json)"]
        PretrainedWeights["Pretrained Model Weights
        (download_pretrain)"]
    end

    subgraph "OpenNRE Code Components"
        TokenizeFn["sentence_encoder.tokenize()"]
        EncoderFn["sentence_encoder.forward()"]
        ModelFn["model.forward() / model.infer()"]
    end

    Sentence --> TokenizeFn
    Entities --> TokenizeFn
    
    WordEmbed --> |"initialize"| EncoderFn
    LM --> |"initialize"| EncoderFn
    
    TokenizeFn --> |"tokens, pos1, pos2"| EncoderFn
    
    EncoderFn --> |"sentence_repr"| ModelFn
    
    RelSchema --> |"initialize"| ModelFn
    PretrainedWeights --> |"initialize"| ModelFn
    
    ModelFn --> |"relation prediction"| Relations
```

Sources: [opennre/pretrain.py:126-178]()

## Usage Example

Here's a simple example of how to download resources and load a pretrained model:

```python
import opennre

# Download datasets and pretrained models
opennre.download('wiki80')
opennre.download('glove')
opennre.download('bert_base_uncased')

# Load a pretrained model
model = opennre.get_model('wiki80_bert_softmax')

# Perform inference
result = model.infer({'text': 'Bill Gates is the founder of Microsoft.', 
                      'h': {'pos': [0, 10]}, 
                      't': {'pos': [25, 34]}})
```

For more detailed usage examples, see the [Usage Examples](#7) page.

Sources: [opennre/pretrain.py:126-178](), [opennre/__init__.py:5]()

---

