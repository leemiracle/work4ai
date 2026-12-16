<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/fastText · page 1 FastText Overview · fetched 2026-11-19 -->

# FastText Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)
- [src/fasttext.cc](src/fasttext.cc)

</details>



## Purpose and Scope

FastText is a library for efficient learning of word representations and text classification. This document provides a high-level overview of the FastText architecture, its main components, and key features. It serves as an entry point for understanding the system before diving into specific components. For detailed information about particular subsystems, refer to their respective pages linked throughout this document.

Sources: [README.md:1-4](), [src/fasttext.cc:50-51]()

## Introduction

FastText is an open-source library developed by Facebook Research that provides efficient solutions for two main natural language processing tasks:

1. **Word Representation Learning**: Learning vector representations (embeddings) of words using skipgram or continuous bag of words (CBOW) models
2. **Text Classification**: Supervised learning for categorizing text into predefined classes

The library is designed with efficiency in mind, making it possible to train models on large datasets in minutes and represent words using subword information, which helps capture morphological details and handle out-of-vocabulary words.

Sources: [README.md:1-2](), [README.md:127-129]()

## Core Architecture

The FastText system architecture consists of several key components that work together to provide its functionality. The following diagram illustrates the high-level structure:

```mermaid
graph TD
    A["FastText"] --> B["Dictionary"]
    A --> C["Model"]
    A --> D["Args"]
    C --> E["Loss Functions"]
    E --> J["HierarchicalSoftmaxLoss"]
    E --> K["NegativeSamplingLoss"]
    E --> L["SoftmaxLoss"]
    E --> M["OneVsAllLoss"]
    C --> N["Matrix Operations"]
    N --> F["DenseMatrix"]
    N --> G["QuantMatrix"]
    N --> H["Vector"]
    A --> P["Quantization"]
    P --> O["ProductQuantizer"]
```

**Key Components:**

- **FastText**: The central class that orchestrates all operations
- **Dictionary**: Manages vocabulary, word IDs, and subword information
- **Model**: Handles the neural network architecture for learning and prediction
- **Args**: Stores configuration parameters for training and prediction
- **Loss Functions**: Different optimization objectives (hierarchical softmax, negative sampling, etc.)
- **Matrix Operations**: Efficient numerical operations for model parameters
- **Quantization**: Model compression techniques to reduce size while maintaining performance

Sources: [src/fasttext.cc:50-51](), [src/fasttext.cc:32-48](), [src/fasttext.cc:233-237]()

## Data Flow and Operation Modes

FastText operates in different modes depending on the task. The following diagram illustrates the data flow for the main operations:

```mermaid
flowchart LR
    subgraph "Input Processing"
        Input["Text Input"] --> Dict["Dictionary Lookup"]
        Dict --> Tokens["Tokenization"]
        Tokens --> Subwords["Subword Extraction"]
    end
    
    subgraph "Word Representation Learning"
        Subwords --> CBOW["CBOW Model"]
        Subwords --> Skip["Skipgram Model"]
        CBOW --> WV["Word Vectors"]
        Skip --> WV
    end
    
    subgraph "Text Classification"
        Subwords --> Sup["Supervised Model"]
        Sup --> Labels["Label Prediction"]
    end
    
    subgraph "Model Optimization"
        WV --> Quant["Quantization"]
        Sup --> Quant
    end
```

FastText supports three main training methods:

1. **Skipgram**: Predicts context words given the current word
2. **CBOW (Continuous Bag of Words)**: Predicts the current word given its context
3. **Supervised**: Uses labeled data to train a text classifier

Sources: [src/fasttext.cc:370-420](), [README.md:131-170](), [README.md:171-226]()

## Code Structure to Functionality Mapping

The following diagram maps the core classes and functions in the codebase to their functionalities:

```mermaid
graph TD
    subgraph "FastText Class Methods"
        Train["train()"] --- WR["Word Representation"]
        Train --- TC["Text Classification"]
        WR --> SG["skipgram()"]
        WR --> CB["cbow()"]
        TC --> SP["supervised()"]
        Pred["predict()"] --> TC
        Test["test()"] --> TC
        GetWV["getWordVector()"] --> WR
        GetSV["getSentenceVector()"] --> WR
        Quant["quantize()"] --> Model["Model Compression"]
    end
    
    subgraph "Dictionary Methods"
        DRead["readFromFile()"] --> Vocab["Vocabulary Building"]
        GetSW["getSubwords()"] --> SubW["Subword Handling"]
    end
    
    subgraph "Model Methods"
        MUpdate["update()"] --> Training["Parameter Updates"]
        MPredict["predict()"] --> Inference["Prediction Logic"]
    end
```

This mapping shows how different methods in the code relate to specific functionalities, helping developers understand where to look for specific features.

Sources: [src/fasttext.cc:370-385](), [src/fasttext.cc:387-404](), [src/fasttext.cc:406-420](), [src/fasttext.cc:453-466]()

## Key Features

### Subword Information

FastText enriches word vectors with subword information, enabling it to:
- Generate meaningful representations for rare words
- Handle out-of-vocabulary words
- Capture morphological patterns

This is implemented by breaking words into character n-grams and representing each word as the sum of its character n-gram vectors.

Sources: [README.md:140-141](), [src/fasttext.cc:112-120]()

### Model Quantization

To reduce the model size while maintaining performance, FastText implements quantization techniques:
- Vector components are compressed using product quantization
- Models can be reduced to a fraction of their original size
- Preserves accuracy while enabling deployment on resource-constrained devices

Sources: [README.md:217-227](), [src/fasttext.cc:323-368]()

### Multiple Interfaces

FastText can be accessed through different interfaces:

| Interface | Description | Use Case |
|-----------|-------------|----------|
| Command-line | Direct execution of FastText binaries | Quick experimentation, batch processing |
| Python API | Python bindings via pybind11 | Integration with Python applications |
| WebAssembly | JavaScript interface | Web-based applications |

Sources: [README.md:114-124](), [setup.py:67-88]()

## Usage Patterns

The following table summarizes the main usage patterns of FastText:

| Task | Model | Command | Output |
|------|-------|---------|--------|
| Word Embeddings | skipgram/cbow | `fasttext skipgram -input data.txt -output model` | `model.bin`, `model.vec` |
| Text Classification | supervised | `fasttext supervised -input train.txt -output model` | `model.bin`, `model.vec` |
| Prediction | supervised | `fasttext predict model.bin test.txt` | Predicted labels |
| Word Vectors | skipgram/cbow | `fasttext print-word-vectors model.bin < queries.txt` | Word vectors |
| Quantization | Any | `fasttext quantize -output model` | `model.ftz` (compressed model) |

Sources: [README.md:135-138](), [README.md:175-178](), [README.md:192-194](), [README.md:151-153](), [README.md:218-221]()

## Internal Data Flow

To better understand how FastText processes data, the following diagram illustrates the internal data flow during training and prediction:

```mermaid
flowchart TD
    subgraph "Training"
        TInput["Input Text"] --> TDict["Dictionary Creation"]
        TDict --> TTok["Tokenization"]
        TTok --> TSub["Subword Extraction"]
        TSub --> TModel["Model Training"]
        TModel --> TOutput["Model Saving"]
    end
    
    subgraph "Prediction"
        PInput["Input Text"] --> PDict["Dictionary Lookup"]
        PDict --> PTok["Tokenization"]
        PTok --> PSub["Subword Extraction"]
        PSub --> PVec["Vector Creation"]
        PVec --> POutput["Label/Vector Output"]
    end
    
    TOutput --> PDict
```

This diagram shows how text is processed through the system during both training and prediction phases.

Sources: [src/fasttext.cc:632-678](), [src/fasttext.cc:453-466]()

## Conclusion

FastText provides an efficient and versatile solution for word representation learning and text classification. Its architecture enables both performance and flexibility while maintaining a relatively simple interface. For more detailed information about specific components, refer to the dedicated wiki pages:

- For the Dictionary implementation, see [Dictionary Implementation](#2.2)
- For the Model architecture, see [Model Architecture](#2.3)
- For training algorithms, see [Training Algorithms](#4)
- For model quantization, see [Model Quantization](#5.1)
- For language interfaces, see [Language Interfaces](#6)

Sources: [README.md:229-276]()

---

