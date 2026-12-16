<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenNRE · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/test_inference.py](tests/test_inference.py)

</details>



OpenNRE is an open-source toolkit that provides a unified framework for implementing neural relation extraction models. This document introduces the basic concepts, system architecture, and core functionalities of OpenNRE, serving as an entry point for understanding the toolkit.

## What is OpenNRE?

OpenNRE is a framework designed for extracting structured relations between entities from plain text. It unifies the input and output interfaces of different relation extraction models and provides scalable options for implementing and experimenting with these models.

Relation extraction is a natural language processing (NLP) task that aims to identify relationships between entities mentioned in text. For example, from the sentence "Bill Gates founded Microsoft", a relation extraction system would extract the relation triple: (Bill Gates, founder of, Microsoft).

```mermaid
graph LR
    A["Plain Text"] --> B["Relation Extraction Model"]
    B --> C["Structured Relation"]
    D["Bill Gates founded Microsoft"] --> E["OpenNRE Model"]
    E --> F["(Bill Gates, founder of, Microsoft)"]
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
```

Sources: [README.md:7-11]()

## System Architecture

OpenNRE implements a modular architecture with four primary components:

1. **Encoder Layer**: Transforms natural language text into vector representations
2. **Model Layer**: Performs relation classification using the encoded representations
3. **Framework Layer**: Manages training, evaluation, and prediction workflows
4. **Data Layer**: Handles data loading, preprocessing, and batching

```mermaid
graph TD
    subgraph "OpenNRE Architecture"
        DataLoader["DataLoaders<br>(SentenceREDataLoader, BagREDataLoader)"] --> Framework["Training Frameworks<br>(SentenceRE, BagRE)"]
        Encoder["Sentence Encoders<br>(BERTEncoder, CNNEncoder, PCNNEncoder)"] --> Model["Relation Extraction Models<br>(SoftmaxNN, BagAttention)"]
        Model --> Framework
        Framework --> Output["Relation Predictions"]
        PretrainedModels["Pre-trained Models<br>(BERT, GloVe)"] -.-> Encoder
        Datasets["Benchmark Datasets<br>(NYT10, Wiki80, TACRED)"] -.-> DataLoader
    end
    
    style DataLoader fill:white
    style Framework fill:white
    style Encoder fill:white
    style Model fill:white
    style Output fill:white
    style PretrainedModels fill:white
    style Datasets fill:white
```

Sources: [README.md:5-13]()

## Key Capabilities

OpenNRE provides several key capabilities to support different relation extraction scenarios:

### Model Support

OpenNRE supports various relation extraction architectures, including:

1. **Sentence-level models**: Process one sentence at a time (e.g., `SoftmaxNN`, `SigmoidNN`)
2. **Bag-level models**: Process multiple sentences containing the same entity pair (e.g., `BagAttention`, `BagAverage`, `BagOne`)

For more details about these models, see [Models](#3).

### Encoder Support

The toolkit provides different text encoding strategies:

1. **BERT-based encoders**: Leverage pre-trained language models for encoding text (`BERTEncoder`, `BERTEntityEncoder`)
2. **CNN-based encoders**: Use convolutional neural networks for efficient encoding (`CNNEncoder`, `PCNNEncoder`)

For more details about encoders, see [Encoders](#4).

### Training Settings

OpenNRE supports two major training paradigms:

1. **Supervised relation extraction**: Training with manually labeled data
2. **Distantly supervised relation extraction**: Training with automatically generated labels using a knowledge base

```mermaid
graph LR
    subgraph "Training Paradigms"
        A["Supervised RE<br>(SentenceRE)"] --> B["Manual annotations<br>High quality / Small scale"]
        C["Distantly Supervised RE<br>(BagRE)"] --> D["Automatic annotations<br>Noisy / Large scale"]
    end
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
```

Sources: [README.md:7-13](), [README.md:126-141]()

### Pretrained Resources

OpenNRE provides access to:

1. **Pretrained models**: Ready-to-use relation extraction models
2. **Benchmark datasets**: Standard datasets for training and evaluating relation extraction systems

The available pretrained models include:

| Model | Dataset | Encoder Type | Notes |
|-------|---------|--------------|-------|
| wiki80_cnn_softmax | Wiki80 | CNN | Fast inference |
| wiki80_bert_softmax | Wiki80 | BERT | Better accuracy |
| wiki80_bertentity_softmax | Wiki80 | BERT with entity features | Best accuracy on Wiki80 |
| tacred_bert_softmax | TACRED | BERT | Standard BERT encoder |
| tacred_bertentity_softmax | TACRED | BERT with entity features | Best accuracy on TACRED |

Sources: [README.md:93-123]()

## Workflow

The typical workflow for using OpenNRE includes:

```mermaid
flowchart TD
    A["1. Choose/Implement<br>Encoder"] --> B["2. Choose/Implement<br>Model"]
    B --> C{"3. Training or Inference?"}
    C -->|Training| D["4a. Prepare Training Data"]
    C -->|Inference| E["4b. Load Pretrained Model"]
    D --> F["5a. Train Model"]
    E --> G["5b. Run Inference"]
    F --> H["6. Evaluate Results"]
    G --> I["6. Get Relation Predictions"]
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
    style G fill:white
    style H fill:white
    style I fill:white
```

### Example Usage

For quick inference using a pretrained model:

```python
import opennre
model = opennre.get_model('wiki80_cnn_softmax')
model.infer({
    'text': 'Bill Gates founded Microsoft in 1975.',
    'h': {'pos': (0, 10)},  # Position of head entity
    't': {'pos': (19, 28)}  # Position of tail entity
})
```

For training a new model, you can use the provided example scripts, which configure the training process with appropriate parameters for different scenarios.

Sources: [README.md:97-116](), [README.md:126-148]()

## System Requirements

### Dependencies

OpenNRE requires the following main dependencies:

- Python 3.6+
- PyTorch 1.6.0 (or compatible version matching your CUDA version)
- Transformers 3.4.0
- Scikit-learn 0.22.1
- NLTK 3.6.4+

For a complete list of dependencies, see [requirements.txt:1-7]().

### Installation

OpenNRE can be installed either as a Python package or by cloning the GitHub repository:

```bash
# Option 1: Install from GitHub
git clone https://github.com/thunlp/OpenNRE.git
cd OpenNRE
pip install -r requirements.txt
python setup.py install

# Option 2: For development
python setup.py develop
```

Sources: [README.md:49-82]()

## Related Pages

For more detailed information about specific components of OpenNRE, refer to the following pages:

- For detailed architecture information, see [System Architecture](#2)
- For relation extraction models, see [Models](#3)
- For sentence encoders, see [Encoders](#4)
- For data handling, see [Data Handling](#5)
- For pretrained resources, see [Pretrained Resources](#6)
- For usage examples, see [Usage Examples](#7)

Sources: [README.md:1-13]()

---

