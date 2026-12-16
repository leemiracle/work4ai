# Page: FastText Overview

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dictionary.cc](src/dictionary.cc)
- [src/dictionary.h](src/dictionary.h)
- [src/fasttext.cc](src/fasttext.cc)
- [src/model.cc](src/model.cc)
- [src/model.h](src/model.h)

</details>



This page provides an overview of the main components that make up the fastText system. These components work together to provide fastText's word embedding and text classification capabilities. For specific implementation details of individual components, see the related pages: [FastText Class](#2.1), [Dictionary Implementation](#2.2), and [Model Architecture](#2.3).

## Core Architecture Overview

The fastText library is built around several key components that work together to provide its functionality. The core architecture consists of the following primary components:

```mermaid
graph TD
    A["FastText"] --> B["Dictionary"]
    A --> C["Model"]
    A --> D["Args"]
    C --> E["Loss Functions"]
    E --> J["Hierarchical Softmax"]
    E --> K["Negative Sampling"]
    E --> L["Softmax"]
    E --> M["OneVsAll"]
    
    B -.-> F["Vocabulary Management"]
    B -.-> G["Subword Information"]
    
    C -.-> H["Input Matrix"]
    C -.-> I["Output Matrix"]
```

The FastText class serves as the central coordinator, managing all components and providing the public interface for training, loading models, making predictions, and retrieving word vectors. The Dictionary handles vocabulary management, word subword relationships, and text preprocessing. The Model implements the neural network architecture and learning algorithms.

Sources: [src/fasttext.cc:50-51](), [src/fasttext.cc:233-237](), [src/dictionary.cc:26-33](), [src/model.cc:35-40]()

## Component Relationships and Responsibilities

The following diagram illustrates the relationships between core components and their primary responsibilities:

```mermaid
classDiagram
    class FastText {
        -Dictionary dict_
        -Model model_
        -Matrix input_
        -Matrix output_
        -Args args_
        +train()
        +loadModel()
        +saveModel()
        +predict()
        +getWordVector()
        +quantize()
    }
    
    class Dictionary {
        -vector<entry> words_
        -vector<int32_t> word2int_
        -int32_t nwords_
        -int32_t nlabels_
        +getSubwords()
        +readFromFile()
        +getId()
        +getLine()
        +computeSubwords()
    }
    
    class Model {
        -Matrix wi_
        -Matrix wo_
        -Loss loss_
        +predict()
        +update()
        +computeHidden()
    }
    
    class Loss {
        <<interface>>
        +forward()
        +predict()
    }
    
    FastText --> Dictionary : owns
    FastText --> Model : owns
    Model --> Loss : uses
```

Each component has well-defined responsibilities:

| Component | Primary Responsibilities |
| --- | --- |
| **FastText** | Main interface for all operations; coordinates other components; handles high-level operations like training, prediction, and model I/O |
| **Dictionary** | Manages vocabulary; handles word tokenization; generates subword information; provides text preprocessing |
| **Model** | Implements neural network architecture; performs forward and backward propagation; computes predictions |
| **Loss** | Defines training objectives; computes loss values; implements prediction logic |
| **Args** | Stores configuration parameters; defines model behavior |

Sources: [src/fasttext.cc:50-51](), [src/fasttext.cc:57-63](), [src/dictionary.h:35-112](), [src/model.h:25-77]()

## FastText Class

The `FastText` class is the central component that coordinates all operations. It serves as the main entry point and maintains references to all other components.

```mermaid
graph TD
    subgraph "FastText Class"
        A["FastText"] --> B["train()"]
        A --> C["predict()"]
        A --> D["getWordVector()"]
        A --> E["saveModel()/loadModel()"]
        A --> F["quantize()"]
    end
    
    subgraph "Internal Components"
        G["dict_: Dictionary"]
        H["model_: Model"]
        I["input_: Matrix"]
        J["output_: Matrix"]
        K["args_: Args"]
    end
    
    A --> G
    A --> H
    A --> I
    A --> J
    A --> K
```

Key responsibilities of the FastText class:
- Initialize and maintain all required components
- Train models (supervised, CBOW, skipgram)
- Make predictions and compute word vectors
- Save and load model data
- Provide interfaces for model quantization

FastText contains several critical member variables:
- `dict_`: Manages the vocabulary and word-to-index mapping
- `model_`: Encapsulates the neural network used for training and prediction
- `input_`: The input word embedding matrix
- `output_`: The output word/label matrix
- `args_`: Configuration parameters for the model

Sources: [src/fasttext.cc:50-51](), [src/fasttext.cc:743-768](), [src/fasttext.cc:453-466](), [src/fasttext.cc:111-120]()

## Dictionary Component

The Dictionary is responsible for managing the vocabulary and handling text preprocessing. It is a crucial component that bridges the gap between raw text and numerical representations that can be processed by the neural network.

```mermaid
graph TD
    subgraph "Dictionary Component"
        A["Dictionary"] --> B["Vocabulary Management"]
        A --> C["Text Tokenization"]
        A --> D["Subword Generation"]
        A --> E["Word/Label Tracking"]
    end
    
    subgraph "Internal Data Structures"
        F["words_: vector<entry>"]
        G["word2int_: vector<int32_t>"]
        H["entry: {word, count, type, subwords}"]
    end
    
    A --> F
    A --> G
    F --> H
```

Dictionary manages:
- Vocabulary building from training data
- Word ID lookup and frequency tracking
- Subword information (n-grams) generation
- Text tokenization and processing
- Label handling for supervised learning

The entry structure contains:
- `word`: The actual string representation
- `count`: Word frequency in the training data
- `type`: Whether the entry is a word or a label
- `subwords`: Vector of subword IDs for the word

Sources: [src/dictionary.h:35-112](), [src/dictionary.cc:26-33](), [src/dictionary.cc:172-195](), [src/dictionary.cc:197-206]()

## Model Component

The Model component implements the neural network architecture used for training and prediction. It manages the computational graph and applies the specified loss function.

```mermaid
graph TD
    subgraph "Model Component"
        A["Model"] --> B["computeHidden()"]
        A --> C["predict()"]
        A --> D["update()"]
    end
    
    subgraph "State Management"
        E["State"] --> F["hidden: Vector"]
        E --> G["output: Vector"]
        E --> H["grad: Vector"]
    end
    
    subgraph "Dependencies"
        I["wi_: Input Matrix"]
        J["wo_: Output Matrix"]
        K["loss_: Loss Function"]
    end
    
    A --> E
    A --> I
    A --> J
    A --> K
```

The Model's responsibilities include:
- Computing hidden layer representations from input word IDs
- Making predictions using the loss function
- Updating model parameters during training
- Managing state during forward and backward passes

The `State` class encapsulates the transient state required during model operations:
- `hidden`: The hidden layer representation 
- `output`: The output layer representation
- `grad`: Gradients for parameter updates
- Tracking loss values and example counts

Sources: [src/model.h:25-77](), [src/model.cc:35-40](), [src/model.cc:42-46](), [src/model.cc:48-63](), [src/model.cc:65-87]()

## Data Flow During Operations

The following diagram shows how data flows through the components during the key operations of training and prediction:

```mermaid
sequenceDiagram
    participant User
    participant FT as FastText
    participant Dict as Dictionary
    participant M as Model
    participant Loss
    
    %% Training flow
    User->>FT: train(args)
    FT->>Dict: readFromFile(input)
    FT->>FT: createModel()
    
    loop For each epoch
        FT->>Dict: getLine(words, labels)
        FT->>M: computeHidden(words)
        M->>Loss: forward(target)
        Loss-->>M: loss value
        M->>M: update weights
    end
    
    %% Prediction flow
    User->>FT: predict(text)
    FT->>Dict: getLine(text, words)
    FT->>M: predict(words)
    M->>M: computeHidden(words)
    M->>Loss: predict(k, threshold)
    Loss-->>M: predictions
    M-->>FT: predictions
    FT-->>User: result
```

The data flow demonstrates how the components interact during key operations:

1. **Training Flow**:
   - Text is read and processed by Dictionary
   - Words and labels are extracted
   - Model computes hidden representations
   - Loss function calculates error
   - Model updates weights

2. **Prediction Flow**:
   - Input text is processed by Dictionary
   - Words are converted to IDs
   - Model computes hidden representation
   - Loss function produces predictions
   - Results are returned to the user

Sources: [src/fasttext.cc:743-768](), [src/fasttext.cc:632-678](), [src/fasttext.cc:453-466](), [src/model.cc:48-63](), [src/model.cc:65-87]()

## Matrix Operations

The numerical operations that power fastText are built on efficient matrix and vector implementations. These components handle the mathematical operations required for word embeddings and neural network computations.

```mermaid
graph TD
    A["Matrix Operations"] --> B["DenseMatrix"]
    A --> C["QuantMatrix"]
    A --> D["Vector"]
    
    B --> E["Row/Column Operations"]
    B --> F["Matrix Multiplication"]
    
    C --> G["Quantized Calculations"]
    C --> H["Compression"]
    
    D --> I["Vector Arithmetic"]
    D --> J["Normalization"]
```

Matrix operations are fundamental to fastText's functionality:
- `DenseMatrix`: Standard dense matrix implementation for storing word embeddings
- `QuantMatrix`: Quantized matrix for model compression
- `Vector`: Vector implementation for efficient calculations

These components provide:
- Efficient storage of word embeddings
- Matrix-vector multiplication for predictions
- Vector operations for similarity calculations
- Dot product calculations for similarity metrics
- Matrix compression techniques

Sources: [src/fasttext.cc:73-80](), [src/fasttext.cc:86-92](), [src/model.cc:42-46]()

## Memory and Resource Management

The core components are designed with efficient memory management in mind, using smart pointers to manage resources:

```mermaid
graph TD
    A["FastText"] -->|"std::shared_ptr"| B["Dictionary"]
    A -->|"std::shared_ptr"| C["Model"]
    A -->|"std::shared_ptr"| D["Args"]
    A -->|"std::shared_ptr"| E["Matrices"]
    
    C -->|"std::shared_ptr"| F["Loss"]
    C -->|"references"| E
```

Key memory management features:
- Shared ownership of components using `std::shared_ptr`
- Dictionary optimizations to limit vocabulary size
- Matrix implementations optimized for specific use cases
- Quantization to reduce memory footprint
- Efficient subword handling to avoid redundant storage

Sources: [src/fasttext.cc:57-63](), [src/model.cc:35-40](), [src/fasttext.cc:323-367]()

## Component Initialization Process

The initialization of components follows a specific sequence to ensure proper setup:

```mermaid
flowchart TD
    A["FastText::train()"] --> B["Create Args"]
    B --> C["Create Dictionary"]
    C --> D["Read input data"]
    D --> E["Initialize matrices"]
    E --> F["Create Loss"]
    F --> G["Create Model"]
    G --> H["Start training threads"]
```

The initialization sequence ensures that:
- Configuration parameters are properly set
- Dictionary is built from training data
- Matrices are initialized with proper dimensions
- Loss function is created based on model type
- Model is initialized with all necessary components
- Training process can begin with all required resources

Sources: [src/fasttext.cc:743-768](), [src/fasttext.cc:233-237](), [src/fasttext.cc:779-816]()

## Summary

FastText's core architecture is built around several key components that work together to provide efficient word embedding and text classification capabilities. The FastText class serves as the central coordinator, while the Dictionary handles vocabulary management and text processing, and the Model implements the neural network architecture and learning algorithms.

These components are designed to be modular and efficient, allowing for flexibility in model configuration and optimization techniques like quantization. The clear separation of responsibilities makes the codebase maintainable and extensible.

---

# Page: FastText Class

# FastText Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fasttext.cc](src/fasttext.cc)

</details>



## Purpose and Scope

This document details the `FastText` class, which serves as the central component and main interface of the fastText library. The class coordinates all core functionalities including model training, text classification, word vector operations, and model persistence. For information about specific model architectures, see [Model Architecture](#2.3), and for the command line interface, see [Command Line Interface](#2.4).

## Class Overview

The `FastText` class orchestrates the interactions between various subsystems of the fastText library, functioning as the main entry point for all operations.

```mermaid
classDiagram
    class "FastText" {
        -Dictionary dict_
        -Matrix input_
        -Matrix output_
        -Model model_
        -Args args_
        -bool quant_
        -DenseMatrix* wordVectors_
        +train(Args)
        +loadModel(string)
        +saveModel(string)
        +predict(words, predictions)
        +getWordVector(Vector, string)
        +quantize(Args)
    }
    
    class "Dictionary" {
        +getLine()
        +getId(string)
        +getWord(int32_t)
        +getSubwords(string)
    }
    
    class "Model" {
        +predict(words, k, threshold, predictions)
        +update(input, target, targetIndex, lr, state)
    }
    
    class "Args" {
        +dim: int
        +lr: real
        +model: model_name
        +loss: loss_name
    }
    
    class "Matrix" {
        +addRow(Vector, int32_t)
        +dotRow(Vector, int32_t)
    }
    
    "FastText" --> "Dictionary" : uses
    "FastText" --> "Model" : manages
    "FastText" --> "Args" : configures
    "FastText" --> "Matrix" : uses for input/output
```

Sources: [src/fasttext.cc:50-51](), [src/fasttext.cc:57-59](), [src/fasttext.cc:61-63](), [src/fasttext.cc:65-71]()

## Core Components

The `FastText` class maintains several key member variables:

| Component | Type | Description |
|-----------|------|-------------|
| `dict_` | `std::shared_ptr<Dictionary>` | Manages vocabulary, word IDs, and subword information |
| `input_` | `std::shared_ptr<Matrix>` | Stores word embeddings or input vectors |
| `output_` | `std::shared_ptr<Matrix>` | Stores output vectors used for prediction |
| `model_` | `std::shared_ptr<Model>` | Handles neural network operations and training |
| `args_` | `std::shared_ptr<Args>` | Contains configuration parameters |
| `quant_` | `bool` | Indicates if the model is quantized |
| `wordVectors_` | `std::unique_ptr<DenseMatrix>` | Precomputed normalized word vectors |

Sources: [src/fasttext.cc:50-51](), [src/fasttext.cc:233-237]()

## Execution Flow

The following diagram illustrates the typical execution flow when using the `FastText` class for different operations:

```mermaid
flowchart TD
    subgraph "User Operations"
        A["Train Model"] --> T[train]
        B["Predict Labels"] --> P[predict/predictLine]
        C["Get Word Vectors"] --> W[getWordVector]
        D["Find Similar Words"] --> N[getNN]
        E["Load/Save Model"] --> S[loadModel/saveModel]
        F["Quantize Model"] --> Q[quantize]
    end

    subgraph "FastText Class Methods"
        T --> |"Initialize Dictionary,\nMatrices, Model"| T1[startThreads]
        T1 --> |"Run Training\nLoops"| T2[trainThread]
        
        P --> |"Process\nInput"| P1[Dictionary::getLine]
        P1 --> P2[Model::predict]
        
        W --> |"Get Subwords"| W1[Dictionary::getSubwords]
        W1 --> |"Sum Vector\nRepresentations"| W2[addInputVector]
        
        N --> |"Compute Query\nVector"| N1[getWordVector]
        N1 --> |"Find Nearest\nNeighbors"| N2[lazyComputeWordVectors]
        
        S --> S1[checkModel/signModel]
        S1 --> |"Save/Load\nComponents"| S2[Args/Dictionary/Matrix save/load]
        
        Q --> |"Select Important\nEmbeddings"| Q1[selectEmbeddings]
        Q1 --> |"Create Quantized\nMatrix"| Q2[QuantMatrix]
    end
```

Sources: [src/fasttext.cc:743-769](), [src/fasttext.cc:453-488](), [src/fasttext.cc:111-120](), [src/fasttext.cc:561-605](), [src/fasttext.cc:192-223](), [src/fasttext.cc:323-368]()

## Model Training

The `FastText` class supports three training modes, each with its own method:

1. **Supervised** (`supervised()`) - For text classification
2. **CBOW** (`cbow()`) - Continuous Bag of Words for word embeddings
3. **Skipgram** (`skipgram()`) - For word embeddings

```mermaid
flowchart LR
    subgraph "Training Process"
        direction TB
        A["train()"] --> |"Initialize\nComponents"| B["buildModel()"]
        B --> C["startThreads()"]
        C --> D["trainThread()"]
        D --> E{Model Type}
        E --> |"supervised"| F["supervised()"]
        E --> |"cbow"| G["cbow()"]
        E --> |"skipgram"| H["skipgram()"]
        
        F & G & H --> I["model_->update()"]
        I --> J["Track\nProgress"]
    end
```

The training process:

1. Initializes the dictionary from input data
2. Creates input/output matrices
3. Builds a model with appropriate loss function
4. Distributes training across multiple threads
5. Processes input text in batches
6. Updates model parameters

Sources: [src/fasttext.cc:743-769](), [src/fasttext.cc:632-678](), [src/fasttext.cc:370-420]()

## Prediction and Classification

For supervised models, the `FastText` class provides several methods for prediction:

| Method | Description |
|--------|-------------|
| `predict()` | Predicts labels for given word IDs |
| `predictLine()` | Predicts labels for a line of text |
| `test()` | Evaluates model on a test dataset |

The prediction process:
1. Converts input text to word IDs through the dictionary
2. Feeds these IDs to the model
3. Returns predicted labels with their probabilities

Sources: [src/fasttext.cc:453-466](), [src/fasttext.cc:468-488](), [src/fasttext.cc:422-451]()

## Word Vector Operations

The `FastText` class provides methods for working with word vectors:

| Method | Description |
|--------|-------------|
| `getWordVector()` | Gets vector representation of a word |
| `getSubwordVector()` | Gets vector for a specific subword |
| `getSentenceVector()` | Gets vector representation of a sentence |
| `getNgramVectors()` | Gets vectors for all n-grams in a word |
| `getNN()` | Finds nearest neighbors of a word |
| `getAnalogies()` | Finds word analogies (e.g., king - man + woman = queen) |

```mermaid
flowchart TD
    subgraph "Word Vector Operations"
        A["getWordVector()"] --> |"Get Subwords"| B["dict_->getSubwords()"]
        B --> |"Sum Vectors"| C["addInputVector()"]
        C --> |"Average"| D["Return Vector"]
        
        E["getNN()"] --> |"Compute Query\nVector"| F["getWordVector()"]
        F --> |"Ensure Word Vectors\nComputed"| G["lazyComputeWordVectors()"]
        G --> |"Find Nearest\nNeighbors"| H["Return Similar Words"]
        
        I["getSentenceVector()"] --> |"Process Sentence"| J["Process Words"]
        J --> |"Get Word\nVectors"| K["getWordVector()"]
        K --> |"Normalize &\nAverage"| L["Return Sentence Vector"]
    end
```

Sources: [src/fasttext.cc:111-127](), [src/fasttext.cc:490-521](), [src/fasttext.cc:523-538](), [src/fasttext.cc:561-626]()

## Model Persistence

The `FastText` class provides methods to save and load models:

| Method | Description |
|--------|-------------|
| `saveModel()` | Saves model to a file |
| `loadModel()` | Loads model from a file |
| `saveVectors()` | Saves word vectors to a file |
| `saveOutput()` | Saves output vectors to a file |

The model format includes:
- A magic number and version for format verification
- Args configuration
- Dictionary data
- Input and output matrices (standard or quantized)

Sources: [src/fasttext.cc:192-211](), [src/fasttext.cc:213-223](), [src/fasttext.cc:129-170](), [src/fasttext.cc:239-272]()

## Quantization

The `FastText` class supports model quantization to reduce model size:

```mermaid
flowchart LR
    subgraph "Quantization Process"
        A["quantize()"] --> |"Select Embeddings"| B["selectEmbeddings()"]
        B --> |"Prune Dictionary"| C["dict_->prune()"]
        C --> |"Optional Retrain"| D["startThreads()"]
        D --> |"Create Quantized\nMatrices"| E["QuantMatrix"]
        E --> |"Rebuild Model"| F["buildModel()"]
    end
```

The quantization process:
1. Selects important embeddings based on vector norms
2. Optionally prunes the dictionary
3. Creates quantized matrices using Product Quantization
4. Rebuilds the model with quantized matrices

Sources: [src/fasttext.cc:323-368](), [src/fasttext.cc:305-321]()

## Thread Management

The `FastText` class manages multi-threaded training through:

| Method | Description |
|--------|-------------|
| `startThreads()` | Initializes and manages training threads |
| `trainThread()` | Executes training in a single thread |
| `keepTraining()` | Determines if training should continue |

Each thread processes a portion of the input file, updating model parameters and tracking progress.

Sources: [src/fasttext.cc:779-816](), [src/fasttext.cc:632-678](), [src/fasttext.cc:628-630]()

## Usage Example Flow

The following diagram demonstrates a typical usage flow of the `FastText` class:

```mermaid
sequenceDiagram
    participant User
    participant FastText
    participant Dict as Dictionary
    participant Mat as Matrix
    participant Mod as Model
    
    User->>FastText: Create Args object
    
    alt Training Flow
        User->>FastText: train(args)
        FastText->>Dict: readFromFile()
        FastText->>FastText: createInputMatrix()
        FastText->>FastText: createOutputMatrix()
        FastText->>FastText: createLoss()
        FastText->>Mod: Create Model
        FastText->>FastText: startThreads()
        loop For each thread
            FastText->>Dict: getLine()
            FastText->>Mod: update()
        end
        User->>FastText: saveModel(filename)
    else Prediction Flow
        User->>FastText: loadModel(filename)
        User->>FastText: predictLine(text)
        FastText->>Dict: getLine()
        FastText->>Mod: predict()
        FastText-->>User: Return predictions
    else Vector Operations
        User->>FastText: loadModel(filename)
        User->>FastText: getWordVector(vec, word)
        FastText->>Dict: getSubwords(word)
        FastText->>Mat: addRow()
        FastText-->>User: Return vector
    end
```

Sources: [src/fasttext.cc:743-769](), [src/fasttext.cc:213-223](), [src/fasttext.cc:468-488](), [src/fasttext.cc:111-120]()

## Error Handling

The `FastText` class implements thorough error handling:

1. File operation errors - When input/output files cannot be opened
2. Format validation - When loading models with incorrect format
3. Compatibility checks - For version and dimension mismatches
4. Runtime validation - For operations not supported by current model type
5. Numeric error detection - For NaN values during training

Sources: [src/fasttext.cc:213-223](), [src/fasttext.cc:172-183](), [src/fasttext.cc:642-676]()

---

# Page: Dictionary Implementation

# Dictionary Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dictionary.cc](src/dictionary.cc)
- [src/dictionary.h](src/dictionary.h)

</details>



The Dictionary component in fastText is responsible for managing the vocabulary of words and labels that appear in the training data. It provides essential functionality for mapping between text and numerical representations, handling subword information (n-grams), and supporting various operations like word frequency thresholding and vocabulary pruning. This document details the implementation of the Dictionary class and its core operations.

For information about how the Dictionary is used within the Model, see [Model Architecture](#2.3).

## Overview of the Dictionary

The Dictionary serves as the bridge between raw text and the numerical representations needed for training and inference in fastText. It maintains a vocabulary of words and their associated information, including word counts, types (word or label), and subword information.

```mermaid
classDiagram
    class "Dictionary" {
        -vector~entry~ words_
        -vector~int32_t~ word2int_
        -vector~real~ pdiscard_
        -unordered_map~int32_t,int32_t~ pruneidx_
        -int32_t size_
        -int32_t nwords_
        -int32_t nlabels_
        -int64_t ntokens_
        +add(string)
        +find(string_view)
        +getId(string_view)
        +getSubwords(int32_t)
        +computeSubwords(string)
        +readFromFile(istream)
        +threshold(int64_t,int64_t)
        +prune(vector~int32_t~)
    }
    
    class "entry" {
        +string word
        +int64_t count
        +entry_type type
        +vector~int32_t~ subwords
    }
    
    Dictionary *-- "many" entry : contains
```

Sources: [src/dictionary.h:35-112](), [src/dictionary.h:28-33]()

## Core Data Structures

The Dictionary class maintains several critical data structures:

1. **`words_`**: A vector of `entry` structs that stores vocabulary information
2. **`word2int_`**: A hash table mapping words to their indices in the `words_` vector
3. **`pdiscard_`**: Stores discard probabilities for subsampling frequent words
4. **`pruneidx_`**: Maps between pruned and original indices when vocabulary is pruned

### The Entry Structure

Each word or label in the dictionary is represented by an `entry` struct containing:
- The word string itself
- Its occurrence count
- Its type (word or label)
- A vector of subword IDs

```mermaid
flowchart TD
    subgraph "Dictionary Structure"
        A["words_: vector&lt;entry&gt;"] --> B1["entry[0]"]
        A --> B2["entry[1]"]
        A --> B3["..."]
        A --> Bn["entry[n]"]
        
        B1 --> C1["word: string"]
        B1 --> C2["count: int64_t"]
        B1 --> C3["type: entry_type"]
        B1 --> C4["subwords: vector&lt;int32_t&gt;"]
        
        D["word2int_: vector&lt;int32_t&gt;"] --> E["Hash Table Mapping\nword → index in words_"]
    end
```

Sources: [src/dictionary.h:28-33](), [src/dictionary.h:48-51]()

## Vocabulary Management

### Adding Words to the Dictionary

When a word is encountered in the training data, it's added to the dictionary using the `add` method:

1. The word is hashed to find its potential position in the `word2int_` table
2. If the word is new, a new entry is created with count=1 and appropriate type
3. If the word already exists, its count is incremented

During vocabulary building, when the dictionary grows too large, less frequent words are automatically thresholded to keep the vocabulary size manageable.

Sources: [src/dictionary.cc:58-71](), [src/dictionary.cc:234-259]()

### Hash Table Implementation

The dictionary uses an open addressing hash table with linear probing to map words to their indices. The core of this implementation is in the `find` method:

```mermaid
flowchart TD
    A["Input Word"] -->|"hash(word)"| B["Compute Hash Value"]
    B --> C["Calculate Initial Index\nid = hash % tableSize"]
    C --> D{"Is position occupied\nby different word?"}
    D -->|"Yes"| E["Move to next position\nid = (id + 1) % tableSize"]
    E --> D
    D -->|"No"| F["Return position"]
```

The hashing function uses the FNV-1a algorithm, which is simple and effective for string hashing.

Sources: [src/dictionary.cc:45-56](), [src/dictionary.cc:163-170]()

## Subword Handling

One of fastText's key features is its ability to represent words as bags of character n-grams. The Dictionary class implements this functionality through several methods:

### Subword Generation Process

When subwords are generated:

1. The word is wrapped with special markers `<` and `>` (BOW and EOW)
2. All character n-grams of length between `minn` and `maxn` are extracted
3. Each n-gram is hashed and mapped to an ID in the bucket space
4. The word itself is also included as a special case

```mermaid
flowchart LR
    A["Input Word: 'cat'"] --> B["Wrap: '&lt;cat&gt;'"]
    B --> C["Generate n-grams:"]
    
    subgraph "n-grams (minn=3, maxn=6)"
        C1["'&lt;ca'"]
        C2["'cat'"]
        C3["'at&gt;'"]
        C4["'&lt;cat'"]
        C5["'cat&gt;'"]
        C6["'&lt;cat&gt;'"]
    end
    
    C --> C1 & C2 & C3 & C4 & C5 & C6
    
    C1 & C2 & C3 & C4 & C5 & C6 -->|"hash(ngram) % bucket"| D["Subword IDs"]
```

Sources: [src/dictionary.cc:172-195](), [src/dictionary.cc:197-206]()

### Handling UTF-8 Characters

The subword generation algorithm is UTF-8 aware. It skips continuation bytes (bytes with the pattern `10xxxxxx`) to ensure n-grams don't break up multi-byte UTF-8 characters.

Sources: [src/dictionary.cc:176-180](), [src/dictionary.cc:183-185]()

## Word Representation in Text Processing

When processing text for training or prediction, the Dictionary converts text into numerical representations suitable for model input:

```mermaid
flowchart TD
    A["Input Text"] --> B["Split into words"]
    B --> C["For each word"]
    C --> D{"Is word in dictionary?"}
    
    D -->|"Yes"| E["Get word ID and subwords"]
    D -->|"No"| F["Generate subwords from word"]
    
    E --> G["Word Ngrams Generation"]
    F --> G
    
    G --> H["Final Numerical Representation"]
```

Sources: [src/dictionary.cc:325-346](), [src/dictionary.cc:383-412]()

## Vocabulary Manipulation

### Thresholding

The `threshold` method removes infrequent words from the dictionary. It:
1. Sorts words by type and frequency
2. Removes words with frequency below a threshold
3. Rebuilds the word2int_ hash table

### Pruning

The `prune` method removes specific words while keeping the structure valid:
1. Separates words and n-grams to be pruned
2. Builds a mapping between old and new indices
3. Reorganizes the words_ vector and rebuilds the word2int_ table

Sources: [src/dictionary.cc:261-292](), [src/dictionary.cc:540-577]()

## Word Subsampling

To improve training efficiency and model quality, frequent words are sometimes randomly discarded during training. The `initTableDiscard` method prepares the probability table for this subsampling based on word frequencies and the sampling threshold parameter `t`.

Sources: [src/dictionary.cc:294-300](), [src/dictionary.cc:120-127]()

## Persistence Operations

The Dictionary supports saving and loading operations to persist the vocabulary state:

### Saving
The `save` method writes the dictionary state to an output stream, including:
- Dictionary size statistics
- All words, their counts, and types
- Pruning index mapping (if applicable)

### Loading
The `load` method reads the dictionary state from an input stream and reconstructs all internal data structures.

Sources: [src/dictionary.cc:481-498](), [src/dictionary.cc:500-533]()

## Integration with fastText

The Dictionary is a core component in the fastText system, interacting closely with other components:

```mermaid
flowchart TD
    A["FastText"] --> B["Dictionary"]
    A --> C["Model"]
    
    B -->|"Provides word IDs\nand subwords"| C
    B -->|"Converts text\nto numerical form"| D["Training/Prediction Process"]
    B -->|"Maps prediction\noutputs to labels"| E["Output/Results"]
    
    subgraph "Dictionary Responsibilities"
        F["Vocabulary Management"]
        G["Word to ID Mapping"]
        H["Subword Generation"]
        I["Label Handling"]
    end
    
    B --- F & G & H & I
```

Sources: [src/dictionary.h:35-112]()

## Performance Considerations

The Dictionary implementation has several performance optimizations:

1. The hash table (word2int_) is sized to maintain a load factor of around 70% for efficient lookups
2. The threshold mechanism prevents the vocabulary from growing too large during training
3. UTF-8 awareness enables proper handling of international characters
4. Subword hashing maps n-grams to a fixed-size bucket space, preventing memory issues with large n-gram vocabularies

Sources: [src/dictionary.cc:242-246](), [src/dictionary.cc:528-529]()

## Conclusion

The Dictionary implementation is a critical component in fastText that bridges the gap between raw text and numerical representations needed for machine learning models. Its design efficiently handles large vocabularies, supports subword information, and provides the necessary infrastructure for both supervised and unsupervised learning tasks in fastText.

Sources: [src/dictionary.h:35-112](), [src/dictionary.cc:9-590]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/model.cc](src/model.cc)
- [src/model.h](src/model.h)

</details>



## Purpose and Scope

This document details the neural network architecture and implementation of the Model component in fastText. The Model class forms the core computational engine for both word representation learning and text classification tasks. This page focuses on the model's internal structure, state management, and operational flows during prediction and training.

For information about the Dictionary implementation that handles vocabulary management, see [Dictionary Implementation](#2.2). For details on specific training algorithms, see [Training Algorithms](#4).

## Model Class Overview

The Model class in fastText implements a shallow neural network architecture with input, hidden, and output layers. It's designed to be flexible enough to support different training objectives (skipgram, CBOW, supervised) through pluggable loss functions.

```mermaid
classDiagram
    class Model {
        -wi_: std::shared_ptr<Matrix>
        -wo_: std::shared_ptr<Matrix>
        -loss_: std::shared_ptr<Loss>
        -normalizeGradient_: bool
        +predict()
        +update()
        +computeHidden()
    }
    
    class State {
        -lossValue_: real
        -nexamples_: int64_t
        +hidden: Vector
        +output: Vector
        +grad: Vector
        +rng: std::minstd_rand
        +getLoss()
        +incrementNExamples()
    }
    
    Model *-- State
```

The Model class has these key components:
- `wi_`: Input-to-hidden weight matrix
- `wo_`: Hidden-to-output weight matrix  
- `loss_`: Loss function implementation
- `normalizeGradient_`: Flag to normalize gradients by input size
- `State`: Inner class for maintaining computation state

Sources: [src/model.h:25-77](), [src/model.cc:35-40]()

## Neural Network Architecture

The fastText model architecture is a shallow neural network with three layers:

```mermaid
flowchart TB
    subgraph "fastText Model Architecture"
        input["Input Layer
        (wi_ Matrix)"]
        hidden["Hidden Layer
        (state.hidden Vector)"]
        output["Output Layer
        (wo_ Matrix)"]
        loss["Loss Function
        (loss_ Object)"]
        
        input --> hidden
        hidden --> output
        output --> loss
    end
```

Key architectural characteristics:

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| Input Layer | `wi_` shared matrix | Maps word/n-gram IDs to distributed representations |
| Hidden Layer | `state.hidden` vector | Aggregates input representations (avg for CBOW) |
| Output Layer | `wo_` shared matrix | Maps hidden representations to output space |
| Loss Function | `loss_` shared object | Computes loss based on model type (softmax, hierarchical softmax, etc.) |

The architecture is intentionally simple but effective, allowing for efficient training and inference while maintaining strong performance on NLP tasks.

Sources: [src/model.h:26-30](), [src/model.cc:35-40]()

## State Management

The `State` inner class maintains computation state during both forward and backward passes. This class is crucial for managing intermediate values and tracking training progress.

```mermaid
flowchart LR
    subgraph "Model State"
        hidden["hidden: Representation Vector"]
        output["output: Output Vector"]
        grad["grad: Gradient Vector"]
        loss["lossValue_: Accumulated Loss"]
        examples["nexamples_: Example Count"]
        rng["rng: Random Number Generator"]
    end
```

The State class:
- Is instantiated with hidden size, output size, and a random seed
- Tracks accumulated loss and processed examples
- Stores the hidden layer representation, output values, and gradients
- Contains a random number generator for operations requiring randomization

Sources: [src/model.h:43-57](), [src/model.cc:18-33]()

## Prediction Flow

When making predictions, the model processes input tokens through several steps:

```mermaid
sequenceDiagram
    participant Client
    participant Model as "Model::predict"
    participant Hidden as "Model::computeHidden"
    participant Matrix as "Matrix::averageRowsToVector"
    participant Loss as "Loss::predict"
    
    Client->>Model: predict(input, k, threshold)
    Model->>Hidden: computeHidden(input, state)
    Hidden->>Matrix: averageRowsToVector(hidden, input)
    Matrix-->>Hidden: Returns hidden representation
    Hidden-->>Model: Hidden representation computed
    Model->>Loss: predict(k, threshold, heap, state)
    Loss-->>Model: Top k predictions
    Model-->>Client: Return Predictions
```

The prediction process:
1. Input word/subword IDs are passed to the model
2. The hidden layer representation is computed by averaging input word vectors
3. The loss function generates predictions based on the hidden representation
4. Top k predictions are returned, filtered by threshold

Sources: [src/model.cc:48-63](), [src/model.cc:42-46]()

## Training Process

The update process during training involves both forward and backward passes:

```mermaid
flowchart TD
    input["Input: Word/Subword IDs"] --> compute["computeHidden:
    Average Input Vectors"]
    compute --> forward["loss_->forward:
    Calculate Loss & Initial Gradients"]
    forward --> normalize["Normalize Gradient (Optional)"]
    normalize --> update["Update Input Matrix (wi_)"]
```

Training steps:
1. Compute the hidden layer representation from input tokens
2. Reset gradients to zero
3. Perform forward pass through the loss function to calculate loss and output layer gradients
4. Backpropagate gradients to the hidden layer
5. Optionally normalize gradients by input size
6. Update input word vectors with the gradients

This process enables the model to learn both word representations and classification parameters simultaneously.

Sources: [src/model.cc:65-87]()

## Model Data Flow

This diagram illustrates how data flows through the model during both prediction and training:

```mermaid
flowchart LR
    subgraph "Data Flow Through Model"
        direction LR
        input["Input IDs
        (words/subwords)"] --> wi["Input Matrix
        (wi_)"]
        wi --> hidden["Hidden Layer
        (state.hidden)"]
        hidden --> wo["Output Matrix
        (wo_)"]
        wo --> output["Output
        (probabilities/scores)"]
        
        output --> loss["Loss Calculation"]
        loss --> backprop["Backpropagation"]
        backprop --> updateWo["Update Output Matrix"]
        updateWo --> updateWi["Update Input Matrix"]
        
        class updateWo,updateWi,backprop,loss style stroke-dasharray: 5 5
    end
```

Note: Dashed elements are only present during training, not prediction.

Sources: [src/model.cc:48-63](), [src/model.cc:65-87]()

## Integration with Loss Functions

The Model class is designed to work with different loss functions through its `loss_` member:

```mermaid
classDiagram
    class Model {
        -loss_: std::shared_ptr<Loss>
    }
    
    class Loss {
        <<abstract>>
        +forward()
        +predict()
    }
    
    class Softmax {
        +forward()
        +predict()
    }
    
    class HSoftmax {
        +forward()
        +predict()
    }
    
    class NegativeSampling {
        +forward()
        +predict()
    }
    
    class OneVsAll {
        +forward()
        +predict()
    }
    
    Model --> Loss
    Loss <|-- Softmax
    Loss <|-- HSoftmax
    Loss <|-- NegativeSampling
    Loss <|-- OneVsAll
```

The Model delegates prediction scoring and loss calculation to the loss function, allowing for different optimization strategies:
- Standard softmax (computationally expensive but accurate)
- Hierarchical softmax (faster with minimal accuracy loss)
- Negative sampling (efficient approximation)
- One-vs-all (for multi-label classification)

Sources: [src/model.h:29](), [src/model.cc:62](), [src/model.cc:78]()

## Technical Specifications

| Property | Description |
|----------|-------------|
| Network Type | Shallow neural network |
| Layers | Input, Hidden, Output |
| Hidden Activation | None (linear) |
| Parameter Sharing | Yes (same embeddings used for input and output) |
| Gradient Updates | Stochastic Gradient Descent |
| Normalization | Optional gradient normalization by input size |
| State Management | Per-operation state tracking |

Sources: [src/model.h:25-77](), [src/model.cc:35-40]()

## Code Implementation Details

The Model class provides these core methods:

1. **Constructor**: Initializes the model with input matrix, output matrix, loss function, and gradient normalization flag
   ```cpp
   Model(std::shared_ptr<Matrix> wi,
         std::shared_ptr<Matrix> wo,
         std::shared_ptr<Loss> loss,
         bool normalizeGradient);
   ```

2. **predict**: Generates predictions for input tokens
   ```cpp
   void predict(const std::vector<int32_t>& input,
               int32_t k,
               real threshold,
               Predictions& heap,
               State& state) const;
   ```

3. **update**: Updates model parameters during training
   ```cpp
   void update(const std::vector<int32_t>& input,
              const std::vector<int32_t>& targets,
              int32_t targetIndex,
              real lr,
              State& state);
   ```

4. **computeHidden**: Computes hidden layer representation
   ```cpp
   void computeHidden(const std::vector<int32_t>& input, 
                     State& state) const;
   ```

Sources: [src/model.h:33-77](), [src/model.cc:35-91]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/args.cc](src/args.cc)
- [src/args.h](src/args.h)

</details>



This document details the command line interface for fastText, explaining how to use it for training models, making predictions, and performing other operations through shell commands. 

For information about the Python interface, see [Python Interface](#6.1).

## Overview

The fastText command line interface provides direct access to all core functionalities through a set of commands and parameters. It is implemented through argument parsing in the Args class, which configures the fastText system based on user inputs.

```mermaid
flowchart LR
    User([User]) --> |"Issues Command"| CLI["fasttext Command"]
    CLI --> |"Parses Arguments"| Args["Args Class"]
    Args --> |"Configures"| FastText["FastText System"]
    FastText --> |"Performs Operation"| Output["Results/Files"]
```

Sources: [src/args.h:30-95](), [src/args.cc:21-55]()

## Command Structure

The basic structure of a fastText command line call is:

```
$ ./fasttext <command> <arguments>
```

Where:
- `<command>` is the main operation (like `supervised`, `cbow`, `skipgram`, etc.)
- `<arguments>` are parameters specified with flags (like `-input`, `-output`, etc.)

### Main Commands

FastText supports the following primary commands:

| Command | Description |
|---------|-------------|
| `supervised` | Train a supervised text classification model |
| `cbow` | Train a continuous bag of words model for word embeddings |
| `skipgram` | Train a skip-gram model for word embeddings |
| `test` | Evaluate a supervised model on a test set |
| `predict` | Make predictions using a trained model |
| `print-word-vectors` | Output word vectors from a trained model |
| `print-sentence-vectors` | Output sentence vectors for input text |
| `quantize` | Quantize a model to reduce its size |

```mermaid
graph TD
    CLI["fasttext Command"] --> Commands{"Command Type"}
    Commands --> Train["Training Commands"]
    Commands --> Inference["Inference Commands"]
    Commands --> Utility["Utility Commands"]
    
    Train --> Supervised["supervised"]
    Train --> CBOW["cbow"]
    Train --> Skipgram["skipgram"]
    
    Inference --> Test["test"]
    Inference --> Predict["predict"]
    
    Utility --> PrintWord["print-word-vectors"]
    Utility --> PrintSent["print-sentence-vectors"]
    Utility --> Quant["quantize"]
```

Sources: [src/args.cc:109-122]()

## Command Arguments

FastText provides numerous command-line arguments organized into several categories.

### Basic Arguments

These arguments are fundamental to most fastText operations:

| Argument | Description | Default |
|----------|-------------|---------|
| `-input` | Training file path | (required) |
| `-output` | Output file path | (required) |
| `-verbose` | Verbosity level (0, 1, 2) | 2 |

Sources: [src/args.cc:246-252]()

### Dictionary Arguments

These arguments control how fastText processes words and builds its dictionary:

| Argument | Description | Default |
|----------|-------------|---------|
| `-minCount` | Minimum word occurrence | 5 |
| `-minCountLabel` | Minimum label occurrence | 0 |
| `-wordNgrams` | Max length of word n-gram | 1 |
| `-bucket` | Number of buckets | 2000000 |
| `-minn` | Min length of char n-gram | 3 |
| `-maxn` | Max length of char n-gram | 6 |
| `-t` | Sampling threshold | 0.0001 |
| `-label` | Labels prefix | "__label__" |

Sources: [src/args.cc:254-268]()

### Training Arguments

These arguments control the model training process:

| Argument | Description | Default |
|----------|-------------|---------|
| `-lr` | Learning rate | 0.05 (0.1 for supervised) |
| `-lrUpdateRate` | Learning rate update frequency | 100 |
| `-dim` | Word vector dimension | 100 |
| `-ws` | Context window size | 5 |
| `-epoch` | Number of training epochs | 5 |
| `-neg` | Number of negative samples | 5 |
| `-loss` | Loss function (ns, hs, softmax, ova) | ns (softmax for supervised) |
| `-thread` | Number of threads | 12 |
| `-pretrainedVectors` | Pretrained vectors file path | "" |
| `-saveOutput` | Whether to save output params | false |
| `-seed` | Random generator seed | 0 |

Sources: [src/args.cc:271-292]()

### Autotune Arguments

These arguments control automatic hyperparameter optimization:

| Argument | Description | Default |
|----------|-------------|---------|
| `-autotune-validation` | Validation file path | "" |
| `-autotune-metric` | Metric objective (f1, f1:label, etc.) | "f1" |
| `-autotune-predictions` | Number of predictions for evaluation | 1 |
| `-autotune-duration` | Maximum duration in seconds | 300 (5 minutes) |
| `-autotune-modelsize` | Model size constraint | "" (unlimited) |

Sources: [src/args.cc:295-308]()

### Quantization Arguments

These arguments control model quantization for reducing model size:

| Argument | Description | Default |
|----------|-------------|---------|
| `-cutoff` | Words and n-grams to retain | 0 |
| `-retrain` | Fine-tune embeddings with cutoff | false |
| `-qnorm` | Quantize norm separately | false |
| `-qout` | Quantize classifier | false |
| `-dsub` | Size of each sub-vector | 2 |

Sources: [src/args.cc:311-323]()

## Argument Parsing Process

When a command is issued, fastText parses the arguments to create an `Args` object that configures the system. The diagram below shows this process:

```mermaid
flowchart TD
    Command["Command Line Input"] --> ParseArgs["parseArgs()"]
    ParseArgs --> CommandType{"Command Type?"}
    CommandType -->|"supervised"| SupConfig["Configure for Supervised Learning<br>Set model=sup, loss=softmax"]
    CommandType -->|"cbow"| CbowConfig["Configure for CBOW<br>Set model=cbow"]
    CommandType -->|"skipgram"| SkipConfig["Skip-gram is default"]
    
    SupConfig --> ParseFlags["Parse Flag Arguments"]
    CbowConfig --> ParseFlags
    SkipConfig --> ParseFlags
    
    ParseFlags --> ArgsObject["Fully Configured Args Object"]
    ArgsObject --> FastTextSystem["Configure FastText System"]
```

Sources: [src/args.cc:109-236]()

## Command Execution Examples

### Training a Text Classification Model

```
$ ./fasttext supervised -input training.txt -output model_classifier -lr 0.5 -epoch 25
```

This command:
1. Selects supervised learning mode
2. Reads training data from `training.txt`
3. Saves the model to `model_classifier.bin`
4. Sets learning rate to 0.5
5. Trains for 25 epochs

### Training Word Embeddings with Skip-gram

```
$ ./fasttext skipgram -input corpus.txt -output model_vectors -dim 300 -ws 5 -epoch 10
```

This command:
1. Selects skip-gram word embedding model
2. Reads corpus from `corpus.txt`
3. Saves vectors to `model_vectors.bin` and `model_vectors.vec`
4. Sets vector dimension to 300
5. Uses context window size 5
6. Trains for 10 epochs

### Making Predictions

```
$ ./fasttext predict model_classifier.bin test.txt
```

This command uses a trained model to predict labels for each line in `test.txt`.

### Quantizing a Model

```
$ ./fasttext quantize -input model.bin -output model.ftz -qnorm -retrain
```

This command compresses the model size while maintaining performance by:
1. Loading the model from `model.bin`
2. Quantizing the vector representations
3. Quantizing the norm separately with `-qnorm`
4. Retraining embeddings with `-retrain`
5. Saving the compressed model to `model.ftz`

## Implementation Details

The command line interface is implemented through the `Args` class, which:
1. Defines default values for all parameters
2. Parses command line arguments
3. Validates parameter combinations
4. Configures the fastText system accordingly

```mermaid
classDiagram
    class Args {
        +input: string
        +output: string
        +lr: double
        +dim: int
        +ws: int
        +epoch: int
        +minCount: int
        +neg: int
        +loss: loss_name
        +model: model_name
        +parseArgs(args: vector~string~)
        +printHelp()
        +save(out: ostream)
        +load(in: istream)
    }
    
    Args --> loss_name
    Args --> model_name
    
    enum loss_name {
        hs
        ns
        softmax
        ova
    }
    
    enum model_name {
        cbow
        sg
        sup
    }
```

Sources: [src/args.h:19-95](), [src/args.cc:21-55]()

## Common Use Cases and Tips

1. **Text Classification**:
   - Use `supervised` command
   - Ensure training data has labels in format `__label__LABELNAME text of the document`
   - Use multiple threads (`-thread`) for faster training
   - Increase epochs (`-epoch`) for better accuracy

2. **Word Embeddings**:
   - Use `skipgram` for better representation of rare words
   - Use `cbow` for faster training
   - Increase dimension (`-dim`) for better representation quality
   - Increase window size (`-ws`) to capture broader context

3. **Model Size Optimization**:
   - Use character n-grams (`-minn` and `-maxn`) to handle out-of-vocabulary words
   - Use quantization (`quantize` command) to reduce model size
   - Apply word pruning (`-cutoff`) to remove rare words

4. **Performance Optimization**:
   - Use autotune to automatically find optimal hyperparameters
   - Adjust learning rate (`-lr`) if training is unstable
   - Use `-verbose 1` or `-verbose 0` to reduce output during training

Sources: [src/args.cc:109-226](), [src/args.cc:246-323]()

---

# Page: Matrix Operations

# Matrix Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/densematrix.h](src/densematrix.h)
- [src/matrix.cc](src/matrix.cc)
- [src/matrix.h](src/matrix.h)
- [src/quantmatrix.cc](src/quantmatrix.cc)
- [src/quantmatrix.h](src/quantmatrix.h)
- [src/vector.cc](src/vector.cc)
- [src/vector.h](src/vector.h)

</details>



## Purpose and Scope

This document covers the matrix and vector operations underpinning the fastText library. These operations form the computational foundation for word embeddings and text classification tasks in fastText. The document focuses on the abstract matrix interface, its implementations (dense and quantized), and vector operations. For specific details about model quantization techniques, see [Model Quantization](#5.1).

```mermaid
graph TD
    A["Matrix Operations Overview"]
    A --> B["Matrix Interface"]
    A --> C["Vector Operations"]
    A --> D["Matrix Implementations"]
    D --> E["DenseMatrix"]
    D --> F["QuantMatrix"]
    
    B -->|"defines interface for"| D
    C -->|"interacts with"| D
    F -->|"uses quantization for"| G["Model Compression"]
```

Sources: [src/matrix.h:1-46](), [src/densematrix.h:1-86](), [src/quantmatrix.h:1-62](), [src/vector.h:1-63]()

## Class Hierarchy

The matrix operations in fastText are built around a hierarchy of matrix classes with an abstract base class (`Matrix`) and concrete implementations (`DenseMatrix` and `QuantMatrix`). These work closely with the `Vector` class to perform numerical computations.

```mermaid
classDiagram
    class Matrix {
        <<abstract>>
        #int64_t m_
        #int64_t n_
        +size(int64_t dim) int64_t
        +dotRow(const Vector&, int64_t) real*
        +addVectorToRow(const Vector&, int64_t, real)*
        +addRowToVector(Vector&, int32_t)*
        +addRowToVector(Vector&, int32_t, real)*
        +averageRowsToVector(Vector&, std::vector<int32_t>)*
        +save(std::ostream&)*
        +load(std::istream&)*
        +dump(std::ostream&)*
    }
    
    class DenseMatrix {
        -intgemm::AlignedVector<real> data_
        +data() real*
        +at(int64_t i, int64_t j) real&
        +zero()
        +uniform(real, unsigned int, int32_t)
        +multiplyRow(const Vector&, int64_t, int64_t)
        +divideRow(const Vector&, int64_t, int64_t)
        +l2NormRow(int64_t) real
        +l2NormRow(Vector&)
    }
    
    class QuantMatrix {
        -std::unique_ptr<ProductQuantizer> pq_
        -std::unique_ptr<ProductQuantizer> npq_
        -std::vector<uint8_t> codes_
        -std::vector<uint8_t> norm_codes_
        -bool qnorm_
        -int32_t codesize_
        +quantizeNorm(const Vector&)
        +quantize(DenseMatrix&&)
    }
    
    class Vector {
        -intgemm::AlignedVector<real> data_
        +data() real*
        +operator[](int64_t i) real&
        +size() int64_t
        +zero()
        +mul(real)
        +norm() real
        +addVector(const Vector&)
        +addVector(const Vector&, real)
        +addRow(const Matrix&, int64_t)
        +addRow(const Matrix&, int64_t, real)
        +mul(const Matrix&, const Vector&)
        +argmax() int64_t
    }
    
    Matrix <|-- DenseMatrix
    Matrix <|-- QuantMatrix
    Vector --> Matrix : interacts with
```

Sources: [src/matrix.h:19-46](), [src/densematrix.h:26-84](), [src/quantmatrix.h:28-60](), [src/vector.h:22-58]()

## Matrix Interface

The `Matrix` abstract class defines the core interface for matrix operations in fastText. It establishes a common API for different matrix implementations while allowing specialized optimizations.

### Key Attributes

- `m_`: Number of rows
- `n_`: Number of columns

### Core Operations

The abstract `Matrix` class defines the following key operations that all implementations must provide:

| Method | Purpose | Signature |
|--------|---------|-----------|
| `dotRow` | Calculate dot product of vector with matrix row | `real dotRow(const Vector&, int64_t)` |
| `addVectorToRow` | Add vector to a row with scaling | `void addVectorToRow(const Vector&, int64_t, real)` |
| `addRowToVector` | Add row to vector (with optional scaling) | `void addRowToVector(Vector&, int32_t, [real])` |
| `averageRowsToVector` | Average multiple rows into a vector | `void averageRowsToVector(Vector&, const std::vector<int32_t>&)` |
| `save/load/dump` | Serialization operations | `void save/load/dump(std::ostream&/std::istream&)` |

Sources: [src/matrix.h:29-42]()

## Vector Operations

The `Vector` class provides fundamental vector operations needed for working with matrices. It's heavily utilized by both matrix implementations.

### Vector Construction and Access

Vectors are created with a specific size and provide array-like access to elements:

```
Vector v(dimension);
real value = v[i];  // Get element
v[i] = value;       // Set element
```

### Core Vector Operations

| Operation | Method | Description |
|-----------|--------|-------------|
| Zero initialization | `zero()` | Set all elements to zero |
| Scaling | `mul(real)` | Multiply all elements by a scalar |
| Norm calculation | `norm()` | Calculate L2 norm of vector |
| Vector addition | `addVector(const Vector&)` | Add another vector |
| Scaled vector addition | `addVector(const Vector&, real)` | Add scaled vector |
| Matrix row addition | `addRow(const Matrix&, int64_t)` | Add row from matrix |
| Matrix multiplication | `mul(const Matrix&, const Vector&)` | Multiply matrix by vector |
| Maximum element | `argmax()` | Find index of maximum element |

Sources: [src/vector.h:20-58](), [src/vector.cc:20-96]()

## DenseMatrix Implementation

The `DenseMatrix` class implements the `Matrix` interface using a contiguous block of memory to store elements in row-major order. It is the primary matrix implementation used during training.

### Memory Layout

```mermaid
graph TD
    subgraph "DenseMatrix Memory Layout"
        A["Row 0"] --> B["Element (0,0)"]
        A --> C["Element (0,1)"]
        A --> D["Element (0,2)"]
        A --> E["..."]
        A --> F["Element (0,n-1)"]
        
        G["Row 1"] --> H["Element (1,0)"]
        G --> I["Element (1,1)"]
        G --> J["..."]
        
        K["..."] --> L["..."]
        
        M["Row m-1"] --> N["Element (m-1,0)"]
        M --> O["..."]
        M --> P["Element (m-1,n-1)"]
    end
```

### Key Methods

Beyond the core `Matrix` interface, `DenseMatrix` provides additional operations:

| Method | Purpose |
|--------|---------|
| `zero()` | Initialize all elements to zero |
| `uniform(real, unsigned int, int32_t)` | Fill with uniform random values |
| `multiplyRow(const Vector&, int64_t, int64_t)` | Multiply rows by corresponding vector elements |
| `divideRow(const Vector&, int64_t, int64_t)` | Divide rows by corresponding vector elements |
| `l2NormRow(int64_t)` | Calculate L2 norm of a row |
| `l2NormRow(Vector&)` | Calculate L2 norms of all rows |

Sources: [src/densematrix.h:26-84]()

## QuantMatrix Implementation

The `QuantMatrix` class provides a memory-efficient implementation of the `Matrix` interface using product quantization techniques. It's primarily used after training to reduce model size.

### Quantization Process

```mermaid
flowchart LR
    A["DenseMatrix"] --> B["Compute Row Norms"]
    B --> C["Normalize Rows"]
    C --> D["Quantize Norms"]
    C --> E["Train ProductQuantizer"]
    E --> F["Compute Codes"]
    F --> G["QuantMatrix"]
    D --> G
```

### Key Components

- `pq_`: Product quantizer for matrix data
- `npq_`: Product quantizer for row norms (when using normalized quantization)
- `codes_`: Quantized codes representing matrix data
- `norm_codes_`: Quantized codes for row norms

### Operation Limitations

The `QuantMatrix` has some limitations compared to `DenseMatrix`:

- `addVectorToRow` is not supported (throws a runtime error)
- `dump` is not supported (throws a runtime error)
- Prioritizes memory efficiency over modification flexibility

Sources: [src/quantmatrix.h:28-60](), [src/quantmatrix.cc:17-125]()

## Matrix-Vector Interactions

The matrix and vector classes in fastText are designed to work together efficiently. Here are the key interaction patterns:

```mermaid
sequenceDiagram
    participant V as Vector
    participant M as Matrix
    
    Note over V,M: Dot Product
    V->>M: dotRow(Vector, rowIndex)
    M-->>V: dot product result
    
    Note over V,M: Add Row to Vector
    V->>M: addRowToVector(Vector, rowIndex)
    M-->>V: vector updated with added row
    
    Note over V,M: Add Vector to Row
    V->>M: addVectorToRow(Vector, rowIndex, scale)
    M-->>V: matrix updated with added vector
    
    Note over V,M: Matrix-Vector Multiplication
    V->>M: mul(Matrix, Vector)
    M-->>V: result of multiplication
```

Sources: [src/matrix.h:35-39](), [src/vector.h:52-56](), [src/vector.cc:54-74]()

## Usage in fastText

Matrix operations are central to fastText's functionality:

1. **Word Embeddings**: In skipgram and CBOW models, matrices store word vectors
2. **Text Classification**: Matrices hold model parameters for classification
3. **Performance Optimization**: Efficient matrix operations are critical for training speed
4. **Model Compression**: Quantized matrices reduce model size for deployment

When working with fastText's source code, most of the neural network computations are expressed through these matrix and vector operations.

Sources: [src/matrix.h:1-46](), [src/vector.h:1-63](), [src/densematrix.h:1-86](), [src/quantmatrix.h:1-62]()

---

# Page: Dense Matrix Implementation

# Dense Matrix Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/densematrix.h](src/densematrix.h)
- [src/matrix.cc](src/matrix.cc)
- [src/matrix.h](src/matrix.h)
- [src/quantmatrix.cc](src/quantmatrix.cc)
- [src/quantmatrix.h](src/quantmatrix.h)

</details>



## Purpose and Scope

This document describes the dense matrix implementation in fastText, which is a fundamental component for numerical operations throughout the library. The dense matrix provides an efficient, non-sparse representation of word vectors and weight matrices used in the neural network architectures. For information about other matrix types, see [Matrix Operations](#3) and for vector-specific operations, see [Vector Operations](#3.2).

Sources: [src/densematrix.h:26-84]()

## Class Structure and Inheritance

The `DenseMatrix` class inherits from the abstract `Matrix` base class, implementing its interface for dense matrix storage and operations. This inheritance relationship provides a common interface for different matrix implementations (like `DenseMatrix` and `QuantMatrix`).

```mermaid
classDiagram
    class Matrix {
        #int64_t m_
        #int64_t n_
        +Matrix()
        +Matrix(int64_t, int64_t)
        +int64_t size(int64_t dim)
        +virtual real dotRow(const Vector&, int64_t) const*
        +virtual void addVectorToRow(const Vector&, int64_t, real)*
        +virtual void addRowToVector(Vector&, int32_t) const*
        +virtual void addRowToVector(Vector&, int32_t, real) const*
        +virtual void averageRowsToVector(Vector&, const std::vector<int32_t>&) const*
        +virtual void save(std::ostream&) const*
        +virtual void load(std::istream&)*
        +virtual void dump(std::ostream&) const*
    }
    
    class DenseMatrix {
        #intgemm::AlignedVector<real> data_
        #void uniformThread(real, int, int32_t)
        +DenseMatrix()
        +DenseMatrix(int64_t, int64_t)
        +DenseMatrix(int64_t, int64_t, real*)
        +real* data()
        +const real* data() const
        +const real& at(int64_t, int64_t) const
        +real& at(int64_t, int64_t)
        +int64_t rows() const
        +int64_t cols() const
        +void zero()
        +void uniform(real, unsigned int, int32_t)
        +void multiplyRow(const Vector&, int64_t, int64_t)
        +void divideRow(const Vector&, int64_t, int64_t)
        +real l2NormRow(int64_t) const
        +void l2NormRow(Vector&) const
    }
    
    Matrix <|-- DenseMatrix
```

Sources: [src/matrix.h:23-43](), [src/densematrix.h:26-84]()

## Data Representation and Storage

The `DenseMatrix` class stores matrix data in an `AlignedVector<real>` named `data_`, with elements arranged in row-major order. This implementation prioritizes memory locality for row-based operations, which are common in fastText's word vector and classification operations.

### Memory Layout

```mermaid
graph TD
    subgraph "DenseMatrix Memory Layout"
        direction LR
        A["m_ rows"] --> Row1
        A --> Row2
        A --> RowN["..."]
        
        subgraph "Row1 (n_ columns)"
            R1C1["data_[0]"] --- R1C2["data_[1]"] --- R1C3["..."] --- R1CN["data_[n_-1]"]
        end
        
        subgraph "Row2 (n_ columns)"
            R2C1["data_[n_]"] --- R2C2["data_[n_+1]"] --- R2C3["..."] --- R2CN["data_[2*n_-1]"]
        end
        
        subgraph "RowN"
            RNC1["..."] --- RNC2["..."] --- RNC3["..."] --- RNCN["data_[m_*n_-1]"]
        end
    end
```

The layout illustrates how a matrix with `m_` rows and `n_` columns is stored in memory. The element at row `i` and column `j` is accessed using the formula `data_[i * n_ + j]`, as implemented in the `at()` method.

Sources: [src/densematrix.h:48-54]()

## Core Operations

The `DenseMatrix` class provides several key operations for machine learning computations:

### Basic Matrix Operations

| Operation | Method | Description |
|-----------|--------|-------------|
| Zero initialization | `zero()` | Sets all matrix elements to zero |
| Random initialization | `uniform(real, unsigned int, int32_t)` | Fills matrix with uniform random values |
| Element access | `at(int64_t, int64_t)` | Access element at specific row and column |
| Row normalization | `l2NormRow(int64_t)` | Computes L2 norm of a specific row |
| All row normalization | `l2NormRow(Vector&)` | Computes L2 norm for all rows |

### Vector-Matrix Operations

| Operation | Method | Description |
|-----------|--------|-------------|
| Row scaling | `multiplyRow(const Vector&, int64_t, int64_t)` | Multiplies rows by corresponding vector elements |
| Row division | `divideRow(const Vector&, int64_t, int64_t)` | Divides rows by corresponding vector elements |
| Dot product | `dotRow(const Vector&, int64_t)` | Computes dot product between vector and matrix row |
| Vector addition | `addVectorToRow(const Vector&, int64_t, real)` | Adds scaled vector to a matrix row |
| Row extraction | `addRowToVector(Vector&, int32_t)` | Adds a row to a vector |
| Scaled row extraction | `addRowToVector(Vector&, int32_t, real)` | Adds a scaled row to a vector |
| Row averaging | `averageRowsToVector(Vector&, const std::vector<int32_t>&)` | Computes average of specified rows |

Sources: [src/densematrix.h:62-75]()

## Persistence Operations

The `DenseMatrix` class includes methods for serialization and deserialization:

| Operation | Method | Description |
|-----------|--------|-------------|
| Save | `save(std::ostream&)` | Serializes matrix to an output stream |
| Load | `load(std::istream&)` | Deserializes matrix from an input stream |
| Dump | `dump(std::ostream&)` | Outputs human-readable representation |

Sources: [src/densematrix.h:76-78]()

## Integration with fastText System

The `DenseMatrix` plays a critical role in the fastText architecture, serving as the primary data structure for storing word embeddings and model weights before quantization.

```mermaid
graph TD
    FastText["FastText Class"] --> Model["Model"]
    Model --> InputMatrix["Input Matrix (DenseMatrix)"]
    Model --> OutputMatrix["Output Matrix (DenseMatrix)"]
    
    InputMatrix --> WordVectors["Word Embeddings"]
    OutputMatrix --> ClassificationWeights["Classification Weights"]
    
    InputMatrix --> QuantizedInputMatrix["Quantized Input Matrix (QuantMatrix)"]
    OutputMatrix --> QuantizedOutputMatrix["Quantized Output Matrix (QuantMatrix)"]
    
    subgraph "Matrix Operations"
        InputMatrix --> DotProduct["dotRow()"]
        InputMatrix --> VectorAddition["addVectorToRow()"]
        InputMatrix --> RowExtraction["addRowToVector()"]
    end
```

In this diagram, we can see that:

1. The `Model` in fastText uses two primary matrices: an input matrix for word embeddings and an output matrix for classification weights
2. Both matrices are initially implemented as `DenseMatrix` objects
3. During quantization, these matrices can be converted to `QuantMatrix` objects for reduced memory footprint
4. Key operations include dot products between vectors and matrix rows, adding vectors to rows, and extracting rows to vectors

Sources: [src/densematrix.h:71-75]()

## Performance Considerations

The `DenseMatrix` class uses `intgemm::AlignedVector<real>` for data storage, which ensures proper memory alignment for efficient vector operations and SIMD instructions. This implementation provides optimal performance for operations that require full matrix scans or frequent row access.

The dense representation is memory-intensive compared to sparse or quantized representations, as it stores every element regardless of value. For this reason, fastText provides the `QuantMatrix` implementation as an alternative for memory-constrained environments.

Sources: [src/densematrix.h:28]()

## Error Handling

The `DenseMatrix` class includes specific error handling for numerical stability:

```cpp
class EncounteredNaNError : public std::runtime_error {
 public:
  EncounteredNaNError() : std::runtime_error("Encountered NaN.") {}
};
```

This exception is thrown when operations result in NaN (Not a Number) values, helping to identify numerical stability issues during training.

Sources: [src/densematrix.h:80-83]()

## Comparison with QuantMatrix

While `DenseMatrix` provides a straightforward and computationally efficient representation, the `QuantMatrix` implementation offers a more memory-efficient alternative through quantization. The table below highlights key differences:

| Feature | DenseMatrix | QuantMatrix |
|---------|-------------|-------------|
| Memory usage | Higher (32-bit float per value) | Lower (8-bit codes) |
| Computational speed | Faster for most operations | Slower due to quantization/dequantization |
| Precision | Full precision | Reduced precision |
| Modifiability | Fully modifiable | Limited modifiability |
| Implementation | Direct array access | Product quantization based |

For applications where model size is critical, `QuantMatrix` can be used after training to compress the model. For training and operations requiring full precision, `DenseMatrix` is the preferred implementation.

Sources: [src/densematrix.h:26-84](), [src/quantmatrix.h:28-59]()

---

# Page: Vector Operations

# Vector Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vector.cc](src/vector.cc)
- [src/vector.h](src/vector.h)

</details>



## Purpose and Scope

This document details the Vector class and operations in fastText, which provides essential mathematical vector functionality for word embeddings, text classification, and other numerical operations within the library. The Vector class implements a variety of vector manipulation methods that form the computational foundation for fastText models. For information about matrix implementations, see [Dense Matrix Implementation](#3.1).

Sources: [src/vector.h:22-58](), [src/vector.cc:20-96]()

## Vector Class Overview

The Vector class in fastText is a numerical vector implementation that provides memory-aligned storage and efficient operations for real-valued vectors. It is used extensively throughout the codebase to represent word embeddings, gradients, and intermediate calculation results.

```mermaid
classDiagram
    class "Vector" {
        -AlignedVector~real~ data_
        +Vector(int64_t)
        +real* data()
        +const real* data() const
        +real& operator[](int64_t)
        +const real& operator[](int64_t) const
        +int64_t size() const
        +void zero()
        +void mul(real)
        +real norm() const
        +void addVector(const Vector&)
        +void addVector(const Vector&, real)
        +void addRow(const Matrix&, int64_t)
        +void addRow(const Matrix&, int64_t, real)
        +void mul(const Matrix&, const Vector&)
        +int64_t argmax()
    }
```

The Vector class stores its data in an aligned vector for potential performance optimization and provides a set of operations for vector manipulation.

Sources: [src/vector.h:22-58]()

## Core Vector Operations

The Vector class provides several categories of operations:

### Basic Element Access and Properties

The Vector class provides fundamental access methods for its elements:

- **Constructor**: Creates a vector of specified dimension
- **data()**: Returns a pointer to the internal data array
- **operator[]**: Provides indexed access to elements
- **size()**: Returns the vector dimension

```cpp
// Example of element access
Vector v(100);
v[0] = 0.5;
real firstElement = v[0];
int64_t dimension = v.size();
```

Sources: [src/vector.h:33-48]()

### Vector Initialization and Scaling

These operations initialize or scale the vector:

- **zero()**: Sets all elements to zero
- **mul(real)**: Multiplies all elements by a scalar value

```mermaid
flowchart LR
    A["Vector [1.0, 2.0, 3.0, 4.0]"] -- "zero()" --> B["Vector [0.0, 0.0, 0.0, 0.0]"]
    C["Vector [1.0, 2.0, 3.0, 4.0]"] -- "mul(2.0)" --> D["Vector [2.0, 4.0, 6.0, 8.0]"]
```

Sources: [src/vector.cc:22-38]()

### Vector-Vector Operations

These operations combine vectors:

- **addVector(const Vector&)**: Adds another vector to this vector
- **addVector(const Vector&, real)**: Adds another vector scaled by a factor

```mermaid
flowchart LR
    subgraph "addVector(source)"
      A1["this = [1.0, 2.0, 3.0]"] --> A2["source = [0.5, 1.5, 2.5]"] --> A3["result = [1.5, 3.5, 5.5]"]
    end
    
    subgraph "addVector(source, 2.0)"
      B1["this = [1.0, 2.0, 3.0]"] --> B2["source = [0.5, 1.5, 2.5]"] --> B3["result = [2.0, 5.0, 8.0]"]
    end
```

The implementation ensures vectors have matching dimensions using assertion checks.

Sources: [src/vector.cc:40-52]()

### Vector-Matrix Operations

The Vector class interacts with the Matrix class in several ways:

- **addRow(const Matrix&, int64_t)**: Adds a row from a matrix to the vector
- **addRow(const Matrix&, int64_t, real)**: Adds a scaled row from a matrix
- **mul(const Matrix&, const Vector&)**: Matrix-vector multiplication, storing result in the vector

```mermaid
flowchart TD
    A["Vector v"] -- "Calls" --> B["v.addRow(Matrix A, rowIndex)"]
    B -- "Delegates to" --> C["A.addRowToVector(v, rowIndex)"]
    
    D["Vector v"] -- "Calls" --> E["v.mul(Matrix A, Vector x)"]
    E -- "For each element i" --> F["v[i] = A.dotRow(x, i)"]
```

These operations are essential for implementing neural network operations in fastText models, particularly for operating on embedding matrices.

Sources: [src/vector.cc:54-74]()

### Utility Operations

Additional utility operations include:

- **norm()**: Calculates the Euclidean (L2) norm of the vector
- **argmax()**: Returns the index of the element with the maximum value

```mermaid
flowchart LR
    A["Vector [3.0, 4.0, 0.0]"] -- "norm()" --> B["5.0"]
    C["Vector [2.0, 5.0, 1.0, 3.0]"] -- "argmax()" --> D["1 (index of 5.0)"]
```

The `norm()` operation computes the square root of the sum of squares of all elements, while `argmax()` iterates through the vector to find the maximum value's index.

Sources: [src/vector.cc:26-32](), [src/vector.cc:76-86]()

## Output Formatting

The Vector class provides stream output formatting to display vector contents:

- **operator<<**: Outputs vector elements with 5 decimal precision

```cpp
// Example output
Vector v(3);
v[0] = 0.12345; v[1] = -1.5; v[2] = 2.0;
// When printed: "0.12345 -1.5 2.0 "
```

Sources: [src/vector.cc:88-94]()

## Role in fastText System

Vector operations form a fundamental building block in the fastText architecture, supporting several key functions:

```mermaid
flowchart TD
    V["Vector Operations"] --> WE["Word Embeddings"]
    V --> TC["Text Classification"]
    V --> SM["Softmax/Loss Functions"]
    V --> PD["Prediction"]
    
    subgraph "Word Embedding Applications"
        WE --> CBOW["CBOW Model"]
        WE --> SG["Skipgram Model"]
        WE --> SWI["Subword Information"]
    end
    
    subgraph "Classification Applications"
        TC --> HS["Hierarchical Softmax"]
        TC --> NS["Negative Sampling"]
        SM --> PD
    end
```

Vector operations are particularly critical for:

1. **Embedding Lookups**: Retrieving and combining word vectors
2. **Gradient Updates**: Modifying weights during training
3. **Similarity Calculations**: Computing vector similarities for predictions
4. **Loss Function Computation**: Calculating loss values during training
5. **Model Inference**: Generating predictions for classification

Sources: [src/vector.h:22-58](), [src/vector.cc:20-96]()

## Performance Considerations

The Vector class uses memory-aligned storage (`intgemm::AlignedVector<real>`) which can improve performance on modern processors by ensuring proper memory alignment for vector operations. This is particularly important for the numerical workloads in fastText.

The implementation uses direct element-wise operations rather than SIMD or parallel processing, focusing on simplicity and clarity. For performance-critical applications with large vectors, the operations could potentially be optimized further.

Sources: [src/vector.h:24]()

## Relationship to Matrix Operations

The Vector class works closely with the Matrix class, with several methods that delegate to matrix operations:

| Vector Method | Matrix Interaction |
|---------------|-------------------|
| `addRow()` | Calls `Matrix::addRowToVector()` |
| `mul()` | Uses `Matrix::dotRow()` for multiplication |

This design creates a clean separation of concerns while allowing efficient interaction between vectors and matrices.

Sources: [src/vector.cc:54-74]()

---

# Page: Training Algorithms

# Training Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/autotune.md](docs/autotune.md)
- [docs/supervised-tutorial.md](docs/supervised-tutorial.md)
- [src/fasttext.cc](src/fasttext.cc)
- [website/siteConfig.js](website/siteConfig.js)
- [website/static/tabber.js](website/static/tabber.js)

</details>



This page describes the different training algorithms implemented in the fastText library. These algorithms are at the core of fastText's capabilities for text classification and word vector representation learning. For details about model architecture, see [Model Architecture](#2.3), and for evaluation metrics, see [Evaluation Metrics](#4.3).

## Overview

FastText provides three main training algorithms:

1. **Supervised learning** - Used for text classification tasks
2. **CBOW (Continuous Bag of Words)** - Used for learning word embeddings 
3. **Skipgram** - Used for learning word embeddings

Each algorithm utilizes the same underlying model architecture but differs in how inputs are processed and how the model is updated during training.

```mermaid
flowchart TB
    subgraph "FastText Library"
        Train["train()"]
        Train --> |"model_name::sup"| Supervised["supervised()"]
        Train --> |"model_name::cbow"| CBOW["cbow()"]
        Train --> |"model_name::sg"| Skipgram["skipgram()"]

        Supervised --> ModelUpdate["Model::update()"]
        CBOW --> ModelUpdate
        Skipgram --> ModelUpdate

        ModelUpdate --> Loss["Loss Functions"]
        Loss --> HS["Hierarchical Softmax"]
        Loss --> NS["Negative Sampling"]
        Loss --> SM["Softmax"]
        Loss --> OVA["One-vs-All"]
    end
```

Sources: [src/fasttext.cc:632-678](), [src/fasttext.cc:743-769]()

## Training Process Flow

The training process in fastText follows these steps:

```mermaid
flowchart TD
    Start([Start Training]) --> Init["Initialize Dictionary & Data"]
    Init --> CreateMatrices["Create Input/Output Matrices"]
    CreateMatrices --> BuildModel["Build Model & Loss Function"]
    BuildModel --> StartThreads["Start Training Threads"]
    StartThreads --> Process["Process Input Data"]
    Process --> Update["Update Model Parameters"]
    Update --> CheckConvergence{"Check for\nconvergence"}
    CheckConvergence --> |"Not converged"| Process
    CheckConvergence --> |"Converged"| End([Training Complete])
```

The training flow for all algorithms is managed by the `train()` method, which:

1. Initializes a dictionary from the input data
2. Creates input and output matrices (either randomly or from pre-trained vectors)
3. Builds the model with the appropriate loss function
4. Starts multiple training threads to process the data in parallel

Sources: [src/fasttext.cc:743-769](), [src/fasttext.cc:779-816]()

## Training Algorithms Details

### Supervised Learning

Supervised learning in fastText is used for text classification tasks. Given a text, the model predicts one or more labels.

```mermaid
flowchart LR
    subgraph "Supervised Learning"
        Input["Input Text"] --> Tokens["Tokenized Text"]
        Tokens --> Features["Word & n-gram Features"]
        Features --> HiddenLayer["Hidden Layer\n(Average of Features)"]
        HiddenLayer --> Output["Output Layer\n(Label Probabilities)"]
        Output --> PredictedLabels["Predicted Labels"]
    end
```

The supervised algorithm:

1. Takes a line of text and its associated labels
2. If using one-vs-all loss, updates for all labels simultaneously
3. Otherwise, randomly selects one label and updates the model
4. Uses subword information (n-grams) to handle out-of-vocabulary words

Sources: [src/fasttext.cc:370-385]()

### CBOW (Continuous Bag of Words)

CBOW predicts a target word based on its context (surrounding words). It learns word embeddings by training the model to predict the middle word given its surrounding context.

```mermaid
flowchart LR
    subgraph "CBOW Algorithm"
        Context["Context Words"] --> Embedding["Context Embeddings"]
        Embedding --> Average["Average Embedding"]
        Average --> Projection["Projection Layer"]
        Projection --> Prediction["Predicted Target Word"]
    end
```

The CBOW algorithm:

1. For each word in the text:
   - Selects a random window size (1 to `ws`)
   - Collects all words and their n-grams within this window
   - Updates the model to predict the center word from its context

Sources: [src/fasttext.cc:387-404]()

### Skipgram

Skipgram is the opposite of CBOW. It predicts context words based on a target word, learning word embeddings by training the model to predict surrounding words given the center word.

```mermaid
flowchart LR
    subgraph "Skipgram Algorithm"
        TargetWord["Target Word"] --> Embedding["Word Embedding"]
        Embedding --> Projection["Projection Layer"]
        Projection --> PredictedContext["Predicted Context Words"]
    end
```

The skipgram algorithm:

1. For each word in the text:
   - Selects a random window size (1 to `ws`)
   - For each position in the window:
     - Updates the model to predict the context word using the target word's n-grams

Sources: [src/fasttext.cc:406-420]()

## Loss Functions

FastText supports four different loss functions for training:

| Loss Function | Flag | Purpose | Characteristics |
|---------------|------|---------|----------------|
| Hierarchical Softmax | `hs` | Efficient training with large output space | Uses a binary tree to reduce computation |
| Negative Sampling | `ns` | Efficient training with large output space | Samples negative examples for faster training |
| Softmax | `softmax` | Standard classification | Full probability distribution over all outputs |
| One-vs-All | `ova` | Multi-label classification | Treats each label independently |

The loss function is selected when creating the model and affects both training speed and model accuracy.

Sources: [src/fasttext.cc:32-48]()

## Training Thread Management

FastText uses multi-threading to speed up the training process. Each thread processes a portion of the input data.

```mermaid
flowchart TB
    subgraph "Thread Management"
        MainThread["Main Thread"] --> StartTraining["startThreads()"]
        StartTraining --> |"Create threads"| T1["Thread 1"]
        StartTraining --> |"Create threads"| T2["Thread 2"]
        StartTraining --> |"Create threads"| T3["Thread 3"] 
        StartTraining --> |"Create threads"| T4["Thread n"]
        
        T1 --> TrainThread["trainThread()"]
        T2 --> TrainThread
        T3 --> TrainThread
        T4 --> TrainThread
        
        TrainThread --> |"Process data"| ModelUpdates["Model Updates"]
        TrainThread --> |"Report"| ProgressTracking["Progress Tracking"]
    end
```

The thread management process:

1. `startThreads()` initializes training variables and creates worker threads
2. Each thread processes a different segment of the input file
3. Threads update a shared token counter and loss value
4. The main thread periodically reports progress
5. Training continues until all threads complete or an exception occurs

Sources: [src/fasttext.cc:632-678](), [src/fasttext.cc:779-816]()

## Key Training Parameters

The following parameters significantly impact training behavior:

| Parameter | Purpose | Default | Typical Range |
|-----------|---------|---------|---------------|
| `-epoch` | Number of training epochs | 5 | 5-50 |
| `-lr` | Learning rate | 0.05 | 0.1-1.0 |
| `-ws` | Window size (context window) | 5 | 2-10 |
| `-dim` | Embedding dimension | 100 | 50-300 |
| `-wordNgrams` | Max length of word n-grams | 1 | 1-5 |
| `-loss` | Loss function | `ns` | `ns`, `hs`, `softmax`, `ova` |
| `-thread` | Number of threads | 12 | 1-# of cores |
| `-bucket` | Number of buckets for hashing | 2,000,000 | Depends on data size |

Sources: [docs/supervised-tutorial.md:394-403](), [docs/supervised-tutorial.md:485-498]()

## Training Progress Monitoring

During training, fastText provides real-time progress information:

```
Progress: 100.0% words/sec/thread: 75366 lr: 0.000000 loss: 3.226064 eta: 0h0m
```

This information includes:
- Training progress as percentage
- Processing speed (words per second per thread)
- Current learning rate (decreases linearly during training)
- Current loss value
- Estimated time remaining

Sources: [src/fasttext.cc:274-303]()

## Automatic Hyperparameter Optimization

FastText includes an automatic hyperparameter tuning feature that can find optimal training parameters:

```mermaid
flowchart TD
    Start([Start Autotuning]) --> Validation["Specify Validation File"]
    Validation --> TuningLoop["Try Parameter Combinations"]
    TuningLoop --> Evaluate["Evaluate on Validation Set"]
    Evaluate --> |"Not best yet"| TuningLoop
    Evaluate --> |"Best so far"| SaveBest["Save Best Parameters"]
    SaveBest --> TimeCheck{"Time limit\nreached?"}
    TimeCheck --> |"No"| TuningLoop
    TimeCheck --> |"Yes"| Retrain["Retrain with Best Parameters"]
    Retrain --> End([Return Optimized Model])
```

Autotuning:
1. Tests different combinations of hyperparameters
2. Evaluates each combination on a validation set
3. Returns the model with the best performance
4. Can optimize for specific metrics (f1-score, precision, recall)
5. Can target a specific model size with quantization

Sources: [docs/autotune.md:15-67]()

## Quantization and Training

Quantization is a compression technique that can be applied after or during training:

1. **Post-training quantization**:
   - Compress a trained model without retraining
   - Minimal impact on accuracy with significant size reduction

2. **Quantization with retraining**:
   - Train a smaller model from scratch
   - Can maintain accuracy while reducing size
   - Uses parameters like `-cutoff`, `-retrain`, `-qnorm`, `-qout`, and `-dsub`

Autotuning can optimize quantization parameters to achieve a specific model size while maximizing accuracy.

Sources: [docs/autotune.md:70-104](), [src/fasttext.cc:323-368]()

## Conclusion

FastText's training algorithms are designed for efficiency and flexibility, supporting both text classification and word embedding tasks. The supervised algorithm is optimized for classification tasks, while CBOW and skipgram focus on learning high-quality word representations. 

The choice of algorithm, loss function, and hyperparameters should be guided by the specific task and dataset characteristics. For optimal results, consider using the automatic hyperparameter tuning feature to find the best configuration for your specific application.

---

# Page: Word Representation Learning

# Word Representation Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fasttext.cc](src/fasttext.cc)

</details>



## Purpose and Scope

This document explains how fastText implements unsupervised learning algorithms to create distributed word representations (word embeddings). It focuses on the Continuous Bag of Words (CBOW) and Skip-gram models that transform words into dense vector representations capturing semantic relationships. For information about supervised text classification, see [Text Classification](#4.2).

## Word Embedding Models Overview

FastText implements two word embedding models:

1. **CBOW (Continuous Bag of Words)**: Predicts a target word from context words
2. **Skip-gram**: Predicts context words from a target word

Both models learn high-dimensional vector representations of words by optimizing a prediction task, but they differ in what they predict.

### Model Architecture

```mermaid
flowchart TD
    subgraph "Word Embedding Architecture"
        direction LR
        
        input["Input Layer"] --> hidden["Hidden Layer (Linear)"]
        hidden --> output["Output Layer"]
        
        subgraph "CBOW Model"
            direction TB
            context["Context Words"] --> target["Target Word"]
        end
        
        subgraph "Skip-gram Model"
            direction TB
            targetSG["Target Word"] --> contextSG["Context Words"]
        end
        
        Loss["Loss Function"] --- output
    end
    
    subgraph "Implementation Components"
        direction TB
        FastText["FastText Class"] --- Args["Args"]
        FastText --- Model["Model"]
        FastText --- Dictionary["Dictionary"]
        Model --- input
    end
```

Sources: [src/fasttext.cc:387-404](), [src/fasttext.cc:406-420]()

## Training Algorithms Implementation

### CBOW Implementation

The CBOW model predicts a target word from its surrounding context words within a specified window size.

```mermaid
flowchart LR
    subgraph "CBOW Implementation"
        direction TB
        input["Input: Sentence"] --> window["Define Window"]
        window --> collect["Collect Context Words"]
        collect --> ngrams["Get Subwords for Context"]
        ngrams --> bow["Create Bag of Words"]
        bow --> update["Update Model"]
    end
```

The implementation:
1. For each position in the text, selects a random window size
2. Collects surrounding words (excluding the target)
3. Gets ngrams (subwords) for each context word
4. Combines these into a bag of words
5. Updates the model to predict the target word from this bag

Sources: [src/fasttext.cc:387-404]()

### Skip-gram Implementation

The Skip-gram model does the reverse: it predicts context words from the target word.

```mermaid
flowchart LR
    subgraph "Skip-gram Implementation" 
        direction TB
        input["Input: Sentence"] --> window["Define Window"]
        window --> target["Get Target Word Ngrams"]
        target --> context["For Each Context Position"]
        context --> update["Update Model"]
    end
```

The implementation:
1. For each position in the text, selects a random window size
2. Gets ngrams (subwords) for the target word 
3. For each context position within the window
4. Updates the model to predict the context word from the target word's ngrams

Sources: [src/fasttext.cc:406-420]()

## Training Flow

```mermaid
flowchart TD
    start["Start Training"] --> args["Parse Arguments"]
    args --> dict["Build Dictionary"]
    dict --> matrix["Initialize Matrices"]
    matrix --> threads["Create Training Threads"]
    threads --> train["Train Model"]
    
    subgraph "Training Loop"
        direction TB
        progress["Calculate Progress"] --> lr["Update Learning Rate"]
        lr --> selectModel{"Select Model Type"}
        selectModel -->|"model_name::cbow"| cbowTrain["Call CBOW Method"]
        selectModel -->|"model_name::sg"| sgTrain["Call Skipgram Method"]
        cbowTrain --> update["Update Counts"]
        sgTrain --> update
        update --> continue{"Continue Training?"}
        continue -->|"Yes"| progress
        continue -->|"No"| done["Training Complete"]
    end
    
    train --> save["Save Model"]
```

The training process:

1. Parses arguments that specify model type, dimensionality, etc.
2. Builds a dictionary from the training corpus
3. Initializes input and output matrices
4. Creates training threads based on the thread count parameter
5. In each thread:
   - Reads text in chunks
   - Updates learning rate based on progress
   - Calls the appropriate training method (CBOW or skipgram)
   - Tracks token count for termination condition

Sources: [src/fasttext.cc:632-816](), [src/fasttext.cc:743-769]()

## Subword Information

A key feature of fastText is its use of subword information:

```mermaid
flowchart LR
    subgraph "Word Vector Computation"
        direction TB
        word["Input Word"] --> ngrams["Extract Ngrams"]
        ngrams --> vectors["Get Vector for Each Ngram"]
        vectors --> average["Average Vectors"]
        average --> result["Final Word Vector"]
    end
```

When computing a word's vector:
1. The word is broken into character n-grams (subwords)
2. Each n-gram's vector is looked up
3. These vectors are averaged to produce the final word vector
4. This enables representation of out-of-vocabulary words

Sources: [src/fasttext.cc:111-120](), [src/fasttext.cc:122-127]()

## Technical Implementation Details

### Model State Management

The training methods maintain a `Model::State` object that contains:
- Thread-specific random number generator
- Dimensionality information
- Loss tracking

This state is passed to model update functions:

```
Model::State state(args_->dim, dict_->nlabels(), threadId + args_->seed);
```

Sources: [src/fasttext.cc:636](), [src/fasttext.cc:386](), [src/fasttext.cc:402](), [src/fasttext.cc:416]()

### Window Size Selection

Both CBOW and Skip-gram use a uniform distribution to randomly select a window size for each target word:

```
std::uniform_int_distribution<> uniform(1, args_->ws);
int32_t boundary = uniform(state.rng);
```

This dynamic window sizing helps create more robust word embeddings by varying the context range.

Sources: [src/fasttext.cc:392-394](), [src/fasttext.cc:410-412]()

## Computation of Word Vectors

Once trained, word vectors can be extracted using the following methods:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `getWordVector` | Gets vector for a word | Averages vectors of all subwords |
| `getSubwordVector` | Gets vector for a specific subword | Directly retrieves from input matrix |
| `getSentenceVector` | Gets vector for a sentence | Averages normalized word vectors |
| `getNgramVectors` | Gets vectors for all n-grams in a word | Returns pairs of n-gram text and vectors |

Sources: [src/fasttext.cc:111-120](), [src/fasttext.cc:122-127](), [src/fasttext.cc:490-521](), [src/fasttext.cc:523-538]()

## Word Similarity and Analogies

FastText provides methods to use the learned word vectors for similarity tasks:

```mermaid
flowchart TD
    subgraph "Word Vector Applications"
        direction TB
        nn["Nearest Neighbors"] --> similar["Find Similar Words"]
        analogies["Word Analogies"] --> relation["Find Relational Words"]
        
        subgraph "Code Implementation"
            direction TB
            getNN["getNN Method"] ----> heap["Heap-based Similarity Search"]
            getAnalogies["getAnalogies Method"] --> vec["Vector Arithmetic"]
            vec --> getNN
        end
    end
```

1. **Nearest Neighbors**: Find similar words to a given word
   - Implementation: `getNN` method computes dot products between the query and all word vectors

2. **Word Analogies**: Solve analogy problems (a:b::c:?)
   - Implementation: `getAnalogies` method performs vector arithmetic (b - a + c)

Sources: [src/fasttext.cc:561-605](), [src/fasttext.cc:607-626]()

## Command-Line Usage

To train word embeddings using fastText:

1. **CBOW Model**:
   ```
   ./fasttext cbow -input data.txt -output model
   ```

2. **Skip-gram Model**:
   ```
   ./fasttext skipgram -input data.txt -output model
   ```

Key training parameters:
- `-dim`: Embedding dimension (default: 100)
- `-ws`: Window size (default: 5)
- `-epoch`: Number of training epochs (default: 5)
- `-minCount`: Discard words with frequency below this (default: 5)
- `-minn`/`-maxn`: Min/max character n-gram length (default: 3-6)
- `-neg`: Number of negatives samples (default: 5)
- `-loss`: Loss function (`ns`, `hs`, `softmax`)

Sources: [src/fasttext.cc:743-769]()

## Relation to Other Components

Word representation learning interacts with other fastText components:

1. **Dictionary**: Maintains vocabulary and subword information
2. **Model**: Handles the neural network architecture
3. **Loss Functions**: Define the training objective (negative sampling, hierarchical softmax, etc.)
4. **Matrix Operations**: Provide efficient numerical computations

This module forms the foundation for both the standalone word embedding functionality and the supervised text classification capabilities of fastText.

Sources: [src/fasttext.cc:32-48](), [src/fasttext.cc:233-237](), [src/fasttext.cc:743-769]()

---

# Page: Text Classification

# Text Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fasttext.cc](src/fasttext.cc)

</details>



This document describes the text classification capabilities in fastText. Text classification is a supervised learning approach within fastText that allows the system to categorize text documents into predefined classes or labels. For information about unsupervised word representation learning (CBOW and skipgram models), see [Word Representation Learning](#4.1).

## 1. Overview of Text Classification in fastText

FastText provides an efficient text classification implementation that combines several key features:

- Linear models with a hidden layer
- Hierarchical softmax for efficient training
- N-gram features to capture partial word information
- Support for multi-label classification
- Quantization capabilities for model compression

The supervised text classification model is designed for speed and efficiency while maintaining competitive accuracy compared to more complex deep learning approaches.

Sources: [src/fasttext.cc:370-385](), [src/fasttext.cc:453-466]()

## 2. Model Architecture

### Text Classification Model Structure

```mermaid
flowchart TD
    subgraph "FastText Supervised Model"
        Input["Input Layer (input_)"] --> Hidden["Hidden Layer (args_->dim)"]
        Hidden --> Output["Output Layer (output_)"]
        Output --> Loss["Loss Function (createLoss())"]
    end
    
    subgraph "Core Components"
        Dict["Dictionary (dict_)"] --> Input
        Args["Args (args_)"] --> Input
        Args --> Hidden
        Args --> Output
        Model["Model (model_)"] --> Loss
    end
    
    subgraph "Text Processing"
        Text["Text Document"] --> Tokenize["Dictionary::getLine()"]
        Tokenize --> WordIDs["Word IDs"]
        Tokenize --> LabelIDs["Label IDs"]
        WordIDs --> Input
        LabelIDs --> Loss
    end
```

The text classification model in fastText follows a shallow neural network architecture. The input text is processed through a bag-of-words or bag-of-n-grams representation, then passed through a hidden layer to produce class predictions.

Key components:
- Input representation: Bag-of-words or bag-of-n-grams
- Hidden layer: Dense vector representation (dimension defined by `args_->dim`)
- Output layer: Linear classifier with one output per class
- Loss functions: Various options including softmax, hierarchical softmax, negative sampling, and one-vs-all

Sources: [src/fasttext.cc:232-237](), [src/fasttext.cc:743-769]()

### Component Interaction for Classification

```mermaid
sequenceDiagram
    participant Client
    participant FastText as "FastText"
    participant Dict as "Dictionary"
    participant Model as "Model"
    participant Loss as "Loss Function"

    Client->>FastText: train(Args)
    FastText->>Dict: readFromFile()
    FastText->>FastText: createRandomMatrix()
    FastText->>FastText: createTrainOutputMatrix()
    FastText->>FastText: createLoss()
    FastText->>Model: new Model(input_, output_, loss, ...)
    FastText->>FastText: startThreads()
    
    loop TrainThread
        FastText->>Dict: getLine()
        FastText->>FastText: supervised()
        FastText->>Model: update()
    end
    
    Client->>FastText: predict()
    FastText->>Model: predict()
    Model->>FastText: predictions
    FastText->>Client: predictions
```

The sequence diagram shows how the components interact during training and prediction for text classification.

Sources: [src/fasttext.cc:370-385](), [src/fasttext.cc:632-678](), [src/fasttext.cc:453-466]()

## 3. Training Process

The training process for text classification involves these key steps:

1. Dictionary creation from training data
2. Initialization of model matrices
3. Training using stochastic gradient descent
4. Model parameter updates based on loss function

### Training Method Implementation

The supervised training method is the core function that handles text classification training:

```
void FastText::supervised(
    Model::State& state,
    real lr,
    const std::vector<int32_t>& line,
    const std::vector<int32_t>& labels) {
  if (labels.size() == 0 || line.size() == 0) {
    return;
  }
  if (args_->loss == loss_name::ova) {
    model_->update(line, labels, Model::kAllLabelsAsTarget, lr, state);
  } else {
    std::uniform_int_distribution<> uniform(0, labels.size() - 1);
    int32_t i = uniform(state.rng);
    model_->update(line, labels, i, lr, state);
  }
}
```

This function takes the processed text (as word IDs), labels, and learning rate, then updates the model parameters. For one-vs-all (OVA) loss, all labels are used as targets; for other loss functions, a random label is selected as the target.

Sources: [src/fasttext.cc:370-385](), [src/fasttext.cc:743-769]()

### Training Parameters

| Parameter | Purpose | Default |
|-----------|---------|---------|
| lr | Learning rate | 0.1 |
| dim | Embedding dimension | 100 |
| ws | Context window size | 5 |
| epoch | Number of training epochs | 5 |
| minCount | Minimum word count | 5 |
| neg | Number of negative samples | 5 |
| loss | Loss function (softmax, ns, hs, ova) | softmax |
| bucket | Number of buckets for hashing | 2M |
| thread | Number of training threads | 12 |
| lrUpdateRate | Rate at which learning rate is updated | 100 |

These parameters can be configured through the `Args` structure to optimize the text classification model for specific datasets and requirements.

Sources: [src/fasttext.cc:743-769]()

## 4. Prediction and Evaluation

### Prediction Process

The prediction process for text classification involves:

1. Processing input text into word IDs
2. Computing the hidden layer representation
3. Calculating output layer scores for each class
4. Selecting top-k classes based on scores
5. Applying a threshold (optional) to filter low-confidence predictions

```mermaid
flowchart TD
    Text["Input Text"] --> Tokens["Word Tokens"]
    Tokens --> WordIDs["Word IDs (dict_->getLine())"]
    WordIDs --> Hidden["Hidden Representation"]
    Hidden --> Scores["Class Scores"]
    Scores --> TopK["Top-K Selection (predict())"]
    TopK --> Threshold["Threshold Filtering"]
    Threshold --> Results["Prediction Results"]
```

Sources: [src/fasttext.cc:453-466](), [src/fasttext.cc:468-488]()

### Evaluation Metrics

FastText uses precision and recall metrics to evaluate classification performance:

```
std::tuple<int64_t, double, double>
FastText::test(std::istream& in, int32_t k, real threshold) {
  Meter meter(false);
  test(in, k, threshold, meter);

  return std::tuple<int64_t, double, double>(
      meter.nexamples(), meter.precision(), meter.recall());
}
```

The `test` function processes a test dataset, makes predictions, and calculates:
- Precision: Proportion of correct predictions among all predicted labels
- Recall: Proportion of correct predictions among all actual labels

Sources: [src/fasttext.cc:422-450]()

## 5. Loss Functions

FastText supports different loss functions for text classification, created by the `createLoss` method:

```
std::shared_ptr<Loss> FastText::createLoss(std::shared_ptr<Matrix>& output) {
  loss_name lossName = args_->loss;
  switch (lossName) {
    case loss_name::hs:
      return std::make_shared<HierarchicalSoftmaxLoss>(
          output, getTargetCounts());
    case loss_name::ns:
      return std::make_shared<NegativeSamplingLoss>(
          output, args_->neg, getTargetCounts());
    case loss_name::softmax:
      return std::make_shared<SoftmaxLoss>(output);
    case loss_name::ova:
      return std::make_shared<OneVsAllLoss>(output);
    default:
      throw std::runtime_error("Unknown loss");
  }
}
```

| Loss Function | Description | Best For |
|---------------|-------------|----------|
| Softmax | Standard softmax classification | Small label sets |
| Hierarchical Softmax (hs) | Efficient tree-based softmax | Large label sets |
| Negative Sampling (ns) | Sample negative examples | Medium label sets |
| One-vs-All (ova) | Multi-label classification | Multiple labels per example |

The choice of loss function significantly impacts both training speed and model performance, especially for datasets with large numbers of labels.

Sources: [src/fasttext.cc:32-48]()

## 6. Performance Optimization

### Model Quantization

FastText supports model quantization to reduce memory usage while maintaining most of the performance:

```
void FastText::quantize(const Args& qargs, const TrainCallback& callback) {
  if (args_->model != model_name::sup) {
    throw std::invalid_argument(
        "For now we only support quantization of supervised models");
  }
  // ... quantization implementation ...
}
```

Quantization converts the floating-point parameters to integer representations, significantly reducing model size and memory footprint. This is particularly useful for deployment in resource-constrained environments.

For more details on quantization, see [Model Quantization](#5.1).

Sources: [src/fasttext.cc:323-368]()

### Subword Features

FastText enhances classification by using subword information:

```
void FastText::getWordVector(Vector& vec, const std::string& word) const {
  const std::vector<int32_t>& ngrams = dict_->getSubwords(word);
  vec.zero();
  for (int i = 0; i < ngrams.size(); i++) {
    addInputVector(vec, ngrams[i]);
  }
  if (ngrams.size() > 0) {
    vec.mul(1.0 / ngrams.size());
  }
}
```

This approach enables the model to:
- Handle out-of-vocabulary words
- Capture morphological information
- Understand word similarities based on character sequences

Sources: [src/fasttext.cc:111-120]()

## 7. Using Text Classification in Code

### Training a Text Classification Model

To train a text classification model:

```cpp
fasttext::Args args;
args.model = fasttext::model_name::sup;  // Supervised model for classification
args.loss = fasttext::loss_name::softmax;  // Using softmax loss
args.input = "training_data.txt";  // Training data path
args.output = "model";  // Output model prefix
args.dim = 100;  // Embedding dimension
args.epoch = 5;  // Number of training epochs

fasttext::FastText fasttext;
fasttext.train(args);
```

### Making Predictions

To classify new text:

```cpp
fasttext::FastText fasttext;
fasttext.loadModel("model.bin");  // Load trained model

std::vector<std::pair<real, std::string>> predictions;
std::stringstream text("example text to classify");
int32_t k = 1;  // Top-k predictions
real threshold = 0.0;  // Prediction score threshold
fasttext.predictLine(text, predictions, k, threshold);

for (const auto& prediction : predictions) {
    std::cout << "Label: " << prediction.second 
              << ", Probability: " << prediction.first << std::endl;
}
```

For more detailed examples, see [Text Classification Examples](#8.2).

Sources: [src/fasttext.cc:453-488]()

## 8. Command Line Interface

The fastText command line interface allows for straightforward training and prediction of text classification models:

| Command | Description | Example |
|---------|-------------|---------|
| train | Train a classification model | `./fasttext supervised -input train.txt -output model` |
| test | Evaluate model on test data | `./fasttext test model.bin test.txt` |
| predict | Classify new text | `./fasttext predict model.bin test.txt` |
| quantize | Compress a trained model | `./fasttext quantize -input model.bin -output model.ftz` |

For more information about the command line interface, see [Command Line Interface](#2.4).

Sources: [src/fasttext.cc:743-769](), [src/fasttext.cc:422-450](), [src/fasttext.cc:453-488](), [src/fasttext.cc:323-368]()

---

# Page: Evaluation Metrics

# Evaluation Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/meter.cc](src/meter.cc)
- [src/meter.h](src/meter.h)

</details>



This document describes the evaluation metrics system implemented in fastText. It covers how classification models are evaluated, what metrics are calculated, and how the underlying code works. For information about training algorithms, see [Training Algorithms](#4) and for model architecture details, see [Model Architecture](#2.3).

## 1. Overview of Evaluation Metrics

The fastText library includes a robust system for evaluating text classification performance. The evaluation system is primarily implemented through the `Meter` class, which calculates and tracks various metrics including precision, recall, F1 score, and precision-recall curves.

```mermaid
flowchart LR
    A["Input Text + Labels"] --> B["FastText Model"]
    B --> C["Predictions"]
    C --> D["Meter"]
    D --> E["Precision"]
    D --> F["Recall"]
    D --> G["F1 Score"]
    D --> H["Precision-Recall Curves"]
```

Sources: [src/meter.h:20-91](), [src/meter.cc:17-214]()

## 2. The Meter Class

The `Meter` class is the central component for evaluation metrics in fastText. It tracks prediction results and calculates various performance metrics.

```mermaid
classDiagram
    class Meter {
        -Metrics metrics_
        -uint64_t nexamples_
        -unordered_map<int32_t, Metrics> labelMetrics_
        -bool falseNegativeLabels_
        +log(labels, predictions)
        +precision()
        +recall()
        +f1Score()
        +precisionAtRecall()
        +recallAtPrecision()
        +precisionRecallCurve()
    }
    
    class Metrics {
        +uint64_t gold
        +uint64_t predicted
        +uint64_t predictedGold
        +vector<pair<real, real>> scoreVsTrue
        +precision()
        +recall()
        +f1Score()
    }
    
    Meter *-- Metrics
```

The `Meter` class contains:
- A global `metrics_` instance that tracks overall performance
- A map of `labelMetrics_` that tracks per-label performance
- A counter `nexamples_` for the number of examples evaluated
- A flag `falseNegativeLabels_` to control handling of false negatives

Sources: [src/meter.h:20-91](), [src/meter.cc:17-22]()

## 3. Core Metrics

The fastText evaluation system calculates three fundamental metrics:

### 3.1 Precision

Precision measures the fraction of predicted labels that are correct:

```
Precision = correct predictions / total predictions
```

In the code, this is calculated as `predictedGold / predicted`.

Sources: [src/meter.h:29-34](), [src/meter.cc:64-66]()

### 3.2 Recall

Recall measures the fraction of true labels that were correctly predicted:

```
Recall = correct predictions / total true labels
```

In the code, this is calculated as `predictedGold / gold`.

Sources: [src/meter.h:35-40](), [src/meter.cc:68-70]()

### 3.3 F1 Score

F1 score is the harmonic mean of precision and recall:

```
F1 = 2 * (precision * recall) / (precision + recall)
```

Equivalently, it can be computed as:

```
F1 = 2 * predictedGold / (predicted + gold)
```

Sources: [src/meter.h:41-47](), [src/meter.cc:72-79]()

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        A["Model Prediction"] --> B["Log Results"]
        B --> C["Calculate Metrics"]
        
        subgraph "Metrics Calculation"
            C --> D["Precision"]
            C --> E["Recall"]
            D & E --> F["F1 Score"]
        end
    end
    
    subgraph "Data Tracked"
        G["gold: True Label Count"]
        H["predicted: Prediction Count"]
        I["predictedGold: Correct Prediction Count"]
    end
    
    B --> G
    B --> H
    B --> I
    G --> E
    H --> D
    I --> D
    I --> E
```

Sources: [src/meter.cc:22-50](), [src/meter.h:20-91]()

## 4. Advanced Metrics

Beyond the core metrics, fastText provides more sophisticated evaluation capabilities:

### 4.1 Precision-Recall Curves

The `precisionRecallCurve` method generates data points for plotting precision against recall at different threshold values. This helps visualize the trade-off between precision and recall.

```mermaid
flowchart TD
    A["scoreVsTrue Pairs"] --> B["Sort by Score"]
    B --> C["Calculate TP/FP Counts"]
    C --> D["Generate Precision/Recall Points"]
    D --> E["Precision-Recall Curve"]
```

Sources: [src/meter.cc:156-195]()

### 4.2 Precision at Recall

`precisionAtRecall` finds the maximum precision that can be achieved while maintaining a recall at or above a specified level. This is useful for applications where a minimum recall is required.

Sources: [src/meter.cc:120-136]()

### 4.3 Recall at Precision

Similarly, `recallAtPrecision` finds the maximum recall that can be achieved while maintaining a precision at or above a specified level. This is useful for applications where high precision is critical.

Sources: [src/meter.cc:138-154]()

## 5. Implementation Details

### 5.1 Logging Predictions

The `log` method is the key entry point for recording prediction results:

```mermaid
flowchart TD
    A["log(labels, predictions)"] --> B["Increment nexamples_"]
    A --> C["Update gold and predicted counts"]
    
    A --> D["Process Each Prediction"]
    D --> E["Update label-specific counts"]
    D --> F["Record score vs. true value"]
    
    A --> G["Process Each True Label"]
    G --> H["Update gold counts"]
    G --> I["Record false negatives (if enabled)"]
```

When a prediction is made, the system:
1. Increments counters for total examples, gold labels, and predictions
2. Records whether each prediction was correct by checking if it matches any gold label
3. Stores the prediction score along with a binary indicator (1.0 for correct, 0.0 for incorrect)

Sources: [src/meter.cc:22-50]()

### 5.2 Per-label vs. Global Metrics

The `Meter` class maintains metrics both globally and per label:

- Global metrics track overall performance across all labels
- Per-label metrics track performance for each individual label

This allows for both overall evaluation and detailed analysis of performance on specific labels.

Sources: [src/meter.h:84-88](), [src/meter.cc:52-62]()

### 5.3 Handling False Negatives

The `falseNegativeLabels_` flag controls whether false negatives (true labels that were not predicted) are explicitly recorded. When enabled, the system adds entries with a special score (`falseNegativeScore = -1.0`) for gold labels that aren't in the predictions list.

Sources: [src/meter.cc:20](), [src/meter.cc:42-49]()

## 6. Usage in the fastText System

The `Meter` class is used in the testing and evaluation phases of fastText:

```mermaid
flowchart LR
    A["Test Data"] --> B["FastText Model"]
    B --> C["Predictions"]
    D["True Labels"] --> E["Meter"]
    C --> E
    E --> F["Calculate Metrics"]
    F --> G["Report Results"]
```

During evaluation:
1. The fastText model generates predictions for test examples
2. True labels and predictions are logged to the `Meter`
3. The `Meter` calculates various metrics
4. Results are reported to the user

Sources: [src/meter.h:56-62](), [src/meter.cc:81-87]()

## 7. Example Metrics Output

When displaying evaluation results, fastText typically shows:

| Metric | Formula | Description |
|--------|---------|-------------|
| N | nexamples_ | Number of test examples |
| P@k | predictedGold / predicted | Precision at k predictions |
| R@k | predictedGold / gold | Recall at k predictions |
| F1 | 2 * P * R / (P + R) | F1 score |

For more complex applications, precision-recall curves can be generated to visualize the trade-off between these metrics at different thresholds.

Sources: [src/meter.cc:81-87]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/crawl-vectors.md](docs/crawl-vectors.md)
- [docs/english-vectors.md](docs/english-vectors.md)
- [docs/language-identification.md](docs/language-identification.md)

</details>



This document provides detailed information about the advanced features available in the fastText library that go beyond basic training and usage. It covers model quantization for efficient storage, automated hyperparameter optimization, and the utilization of pre-trained word vectors. For information about basic training algorithms, see [Training Algorithms](#4).

## 1. Model Quantization

Model quantization is a technique implemented in fastText to reduce model size while preserving most of the performance. This feature is particularly valuable for deployment in resource-constrained environments or mobile applications.

### 1.1 Overview of Quantization

Quantization in fastText works by reducing the precision of the model's weights, specifically in the input and output matrices which typically consume the most memory. Instead of storing full precision floating-point values, the quantization process maps these values to a smaller set of representatives.

```mermaid
flowchart LR
    subgraph "Quantization Process"
        A["Original Model (Large)"] --> B["Quantization Process"]
        B --> C["Quantized Model (Small)"]
    end
    
    subgraph "Matrix Transformation"
        D["Dense Matrix\n(32-bit floats)"] --> E["Product Quantizer"]
        E --> F["Quantized Matrix\n(compressed representation)"]
    end
    
    A -.-> D
    C -.-> F
```

Sources: docs/crawl-vectors.md

### 1.2 Implementation Details

The quantization mechanism relies on the `ProductQuantizer` class which implements vector quantization for dimensionality reduction. It divides each vector into segments and quantizes each segment separately.

```mermaid
classDiagram
    class FastText {
        quantize(args)
    }
    class ProductQuantizer {
        dim
        dsub
        nbits
        ksub
        compute_code(x)
        quantize(x)
    }
    class QuantMatrix {
        m
        n
        codeSize
        codes
        centroids
        at(i, j)
    }
    
    FastText --> ProductQuantizer : uses
    FastText --> QuantMatrix : creates
    ProductQuantizer --> QuantMatrix : configures
```

The quantization process typically reduces model size by 8-10x with minimal loss in accuracy.

### 1.3 How to Use Quantization

Quantization can be applied to pre-trained models through both the command-line interface and the Python API:

**Command Line Usage:**
```
$ ./fasttext quantize -input model.bin -output model.ftz
```

**Python API Usage:**
```python
import fasttext

# Load existing model
model = fasttext.load_model('model.bin')

# Quantize the model
model.quantize(input='model.bin', output='model.ftz')
```

## 2. Automatic Hyperparameter Tuning

fastText includes a feature for automatically optimizing hyperparameters to improve model performance without manual trial and error.

### 2.1 Overview of Hyperparameter Tuning

The automatic hyperparameter tuning system explores different configuration settings to find an optimal set of parameters for a specific task and dataset.

```mermaid
flowchart TD
    A["Input Dataset"] --> B["Autotune Module"]
    B --> C["Parameter Exploration"]
    C --> D["Model Training with Various Parameters"]
    D --> E["Performance Evaluation"]
    E --> F["Parameter Selection"]
    F --> G["Optimized Model"]
    
    subgraph "Parameters Explored"
        H["Learning Rate"]
        I["Word n-grams"]
        J["Dimension"]
        K["Epoch Count"]
    end
    
    C --- H
    C --- I
    C --- J
    C --- K
```

### 2.2 Implementation and Usage

fastText's autotune functionality evaluates different parameter combinations using a validation set. It optimizes for the best F1 score in classification tasks or lowest loss in word vector training.

**Command Line Usage:**
```
$ ./fasttext supervised -input train.txt -output model -autotune-validation valid.txt
```

**Python API Usage:**
```python
import fasttext

# Train with autotune
model = fasttext.train_supervised(
    input='train.txt',
    autotuneValidationFile='valid.txt'
)
```

## 3. Pre-trained Word Vectors

fastText provides extensive collections of pre-trained word vectors in multiple languages, saving users the computational expense of training their own.

### 3.1 Available Pre-trained Models

fastText offers word vectors for 157 languages, trained on Common Crawl and Wikipedia data, as well as specialized English word vectors.

```mermaid
flowchart TD
    A["Pre-trained Word Vectors"] --> B["Multilingual Vectors\n(157 languages)"]
    A --> C["English Vectors"]
    A --> D["Language Identification Models"]
    
    B --> E["Wikipedia + Common Crawl\n300 dimensions"]
    
    C --> F["wiki-news-300d-1M"]
    C --> G["crawl-300d-2M"]
    
    D --> H["lid.176.bin\n(126MB)"]
    D --> I["lid.176.ftz\n(917KB compressed)"]
```

Sources: docs/crawl-vectors.md, docs/english-vectors.md, docs/language-identification.md

### 3.2 Using Pre-trained Vectors

Pre-trained vectors can be easily downloaded and used through the Python API or command line:

```python
# Python download and usage
import fasttext.util
fasttext.util.download_model('en', if_exists='ignore')
ft = fasttext.load_model('cc.en.300.bin')
word_vector = ft.get_word_vector('hello')
```

The models are available in both binary (.bin) format and text (.vec) format. Binary models support querying vectors for out-of-vocabulary words due to subword information.

### 3.3 Dimension Reduction for Pre-trained Vectors

fastText provides functionality to reduce the dimensionality of pre-trained word vectors, which helps when working with models in memory-constrained environments:

```mermaid
flowchart LR
    A["Original Vector\n(300 dimensions)"] --> B["Dimension\nReducer"]
    B --> C["Reduced Vector\n(100 dimensions)"]
    
    subgraph "Implementation"
        D["fasttext.util.reduce_model()"]
    end
    
    B --- D
```

Sources: docs/crawl-vectors.md

**Example usage:**
```python
import fasttext
import fasttext.util

# Load model
ft = fasttext.load_model('cc.en.300.bin')

# Reduce dimensions
fasttext.util.reduce_model(ft, 100)

# Use or save reduced model
ft.save_model('cc.en.100.bin')
```

## 4. Language Identification

fastText includes pre-trained models for identifying the language of text, supporting 176 languages in the standard model and 218 languages in the newer NLLB model.

### 4.1 Available Models

Two main language identification models are available:
- `lid.176.bin` (126MB): More accurate but larger
- `lid.176.ftz` (917KB): Compressed version with slightly lower accuracy
- `lid218e.bin` (1.2GB): Newer model from the NLLB project with more languages

### 4.2 Implementation and Usage

Language identification operates as a text classification model where each language is a separate class.

```python
# Example usage
import fasttext

# Load model
model = fasttext.load_model('lid.176.bin')

# Predict language
predictions = model.predict("Hello, world!")  # Returns ('__label__en',)
```

The model returns language labels with ISO codes, and can also provide probability scores for multiple potential languages.

## Summary

fastText's advanced features extend its capabilities beyond basic word embeddings and text classification. The quantization functionality enables efficient model deployment, automatic hyperparameter tuning simplifies the training process, and pre-trained vectors for numerous languages allow immediate application without extensive training. These features make fastText a versatile tool for both research and production NLP applications.

```mermaid
flowchart TD
    A["fastText Advanced Features"] --> B["Model\nQuantization"]
    A --> C["Hyperparameter\nTuning"]
    A --> D["Pre-trained\nWord Vectors"]
    A --> E["Language\nIdentification"]
    
    B --> B1["ProductQuantizer"]
    B --> B2["QuantMatrix"]
    
    C --> C1["Automated Parameter\nSelection"]
    
    D --> D1["Multilingual Vectors"]
    D --> D2["Dimension Reduction"]
    
    E --> E1["Language Classification"]
    E --> E2["Probability Scoring"]
```

Sources: docs/crawl-vectors.md, docs/language-identification.md, docs/english-vectors.md

---

# Page: Model Quantization

# Model Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/productquantizer.cc](src/productquantizer.cc)
- [src/productquantizer.h](src/productquantizer.h)

</details>



This document describes the model quantization system in fastText, which reduces model size while preserving performance. Quantization is a compression technique that enables deployment of fastText models in memory-constrained environments such as mobile devices and web browsers.

For information about automatic hyperparameter tuning, see [Automatic Hyperparameter Tuning](#5.2). For details on the overall model architecture, see [Model Architecture](#2.3).

## Overview of Quantization in fastText

Model quantization in fastText uses a technique called Product Quantization (PQ) to compress the model's weight matrices. This approach reduces memory usage by representing high-dimensional vectors using compact codes with minimal loss in accuracy.

```mermaid
flowchart LR
    A["Original Model"] --> B["Quantization Process"]
    B --> C["Compressed Model"]
    
    subgraph "Quantization Process"
        D["Split Vectors into Subvectors"] --> E["Train Centroids for Each Subvector Space"]
        E --> F["Replace Vectors with Centroid Codes"]
    end
    
    subgraph "Memory Benefits"
        G["Large Float Matrices (4 bytes/value)"] --> H["Compact Index Codes (1 byte/subvector)"]
    end
```

Sources: [src/productquantizer.h:41-61](), [src/productquantizer.cc:148-175]()

The quantization process typically reduces model size by 4-8x with only a small accuracy loss, making it suitable for deployment in resource-constrained environments.

## Product Quantizer Implementation

The core of fastText's quantization system is the `ProductQuantizer` class, which implements the product quantization algorithm.

```mermaid
classDiagram
    class ProductQuantizer {
        -nbits_: int32_t = 8
        -ksub_: int32_t = 256
        -dim_: int32_t
        -nsubq_: int32_t
        -dsub_: int32_t
        -lastdsub_: int32_t
        -centroids_: vector~real~
        +train(n: int, x: real*): void
        +compute_code(x: real*, code: uint8_t*): void
        +compute_codes(x: real*, codes: uint8_t*, n: int32_t): void
        +mulcode(x: Vector&, codes: uint8_t*, t: int32_t, alpha: real): real
        +addcode(x: Vector&, codes: uint8_t*, t: int32_t, alpha: real): void
        +save(out: ostream&): void
        +load(in: istream&): void
    }
```

Sources: [src/productquantizer.h:22-61]()

Key characteristics of the Product Quantizer:
- Uses 8 bits per subvector (`nbits_`), allowing for 256 (`ksub_`) centroids per subvector
- Divides input vectors into multiple subvectors of equal size (`dsub_`)
- Maintains a codebook of centroids for each subvector space
- Provides methods for training, encoding vectors, and operating on quantized vectors

## Quantization Process

### Vector Decomposition and Centroid Training

The quantization process begins by dividing vectors into smaller subvectors and training a separate quantizer for each subvector space.

```mermaid
flowchart TD
    A["Input Vector (dim=100)"] --> B["Split into Subvectors"]
    B --> C1["Subvector 1 (dim=20)"]
    B --> C2["Subvector 2 (dim=20)"]
    B --> C3["Subvector 3 (dim=20)"]
    B --> C4["Subvector 4 (dim=20)"]
    B --> C5["Subvector 5 (dim=20)"]
    
    subgraph "K-means Clustering"
        D["Train 256 Centroids per Subvector Space"]
    end
    
    C1 --> D
    C2 --> D
    C3 --> D
    C4 --> D
    C5 --> D
```

Sources: [src/productquantizer.cc:148-175](), [src/productquantizer.cc:135-147]()

The training process uses k-means clustering to identify representative centroids in each subvector space:

1. The input vectors are divided into subvectors of size `dsub_`
2. For each subvector space, k-means clustering is performed to find `ksub_` (256) centroids
3. The centroids are stored in the `centroids_` vector for later use during quantization

The `train` method handles this process, randomly selecting vectors for training if there are too many available:

```
void ProductQuantizer::train(int32_t n, const real* x) {
    // ...
    for (auto m = 0; m < nsubq_; m++) {
        // ...
        kmeans(xslice.data(), get_centroids(m, 0), np, d);
    }
}
```

Sources: [src/productquantizer.cc:149-175]()

### Vector Quantization

Once the quantizer is trained, vectors can be encoded as a series of centroid indices, with each index using just 8 bits (1 byte) of storage:

```mermaid
flowchart LR
    A["Original Vector (100 floats = 400 bytes)"] --> B["Quantization"]
    B --> C["Quantized Vector (5 bytes = 1 byte per subvector)"]
    
    subgraph "Subvector 1"
        D1["Find Nearest Centroid"] --> E1["Store Centroid Index (0-255)"]
    end
    
    subgraph "Subvector 2"
        D2["Find Nearest Centroid"] --> E2["Store Centroid Index (0-255)"]
    end
    
    subgraph "Subvector n"
        D3["Find Nearest Centroid"] --> E3["Store Centroid Index (0-255)"]
    end
```

Sources: [src/productquantizer.cc:215-229]()

The quantization is implemented in the `compute_code` and `compute_codes` methods:

```
void ProductQuantizer::compute_code(const real* x, uint8_t* code) const {
    auto d = dsub_;
    for (auto m = 0; m < nsubq_; m++) {
        // ...
        assign_centroid(x + m * dsub_, get_centroids(m, 0), code + m, d);
    }
}
```

Sources: [src/productquantizer.cc:215-223]()

### Operations on Quantized Vectors

The `ProductQuantizer` provides methods to perform operations directly on quantized vectors without fully decompressing them:

1. `mulcode` - Computes the dot product between a vector and a quantized vector
2. `addcode` - Adds a quantized vector to an existing vector

```
real ProductQuantizer::mulcode(
    const Vector& x,
    const uint8_t* codes,
    int32_t t,
    real alpha) const {
    real res = 0.0;
    // ...
    for (auto m = 0; m < nsubq_; m++) {
        const real* c = get_centroids(m, code[m]);
        // ...
        for (auto n = 0; n < d; n++) {
            res += x[m * dsub_ + n] * c[n];
        }
    }
    return res * alpha;
}
```

Sources: [src/productquantizer.cc:177-195]()

## Distance Computation in Quantized Space

The product quantizer uses squared Euclidean distance to find the nearest centroid for each subvector during quantization:

```
real distL2(const real* x, const real* y, int32_t d) {
    real dist = 0;
    for (auto i = 0; i < d; i++) {
        auto tmp = x[i] - y[i];
        dist += tmp * tmp;
    }
    return dist;
}
```

Sources: [src/productquantizer.cc:19-26]()

This distance function is used by `assign_centroid` to map each subvector to its nearest centroid:

```
real ProductQuantizer::assign_centroid(
    const real* x,
    const real* c0,
    uint8_t* code,
    int32_t d) const {
    // ...
    for (auto j = 1; j < ksub_; j++) {
        // ...
        real disij = distL2(x, c, d);
        if (disij < dis) {
            code[0] = (uint8_t)j;
            dis = disij;
        }
    }
    // ...
}
```

Sources: [src/productquantizer.cc:56-73]()

## Integration with fastText Model

The quantization system integrates with the broader fastText architecture to compress both the input and output weight matrices:

```mermaid
flowchart TD
    A["FastText"] --> B["Model"]
    B --> C["Input Matrix (Dense)"]
    B --> D["Output Matrix (Dense)"]
    
    E["Quantization Process"] --> F["QuantMatrix"]
    
    C --> E
    D --> E
    
    F --> G["ProductQuantizer"]
    F --> H["Codes (uint8_t arrays)"]
```

Sources: [src/productquantizer.h:41-61]()

The quantization process allows for significant model size reduction:

| Component | Original Size | Quantized Size | Compression Ratio |
|-----------|---------------|----------------|-------------------|
| Input Matrix | 4 bytes per value | ~1 byte per value | ~4x |
| Output Matrix | 4 bytes per value | ~1 byte per value | ~4x |
| Overall Model | 100s of MB | 10s of MB | ~4-8x |

## Persistence

The `ProductQuantizer` provides methods to save and load its state to/from disk:

```
void ProductQuantizer::save(std::ostream& out) const {
    out.write((char*)&dim_, sizeof(dim_));
    out.write((char*)&nsubq_, sizeof(nsubq_));
    out.write((char*)&dsub_, sizeof(dsub_));
    out.write((char*)&lastdsub_, sizeof(lastdsub_));
    out.write((char*)centroids_.data(), centroids_.size() * sizeof(real));
}
```

Sources: [src/productquantizer.cc:232-238]()

```
void ProductQuantizer::load(std::istream& in) {
    in.read((char*)&dim_, sizeof(dim_));
    in.read((char*)&nsubq_, sizeof(nsubq_));
    in.read((char*)&dsub_, sizeof(dsub_));
    in.read((char*)&lastdsub_, sizeof(lastdsub_));
    centroids_.resize(dim_ * ksub_);
    for (auto i = 0; i < centroids_.size(); i++) {
        in.read((char*)&centroids_[i], sizeof(real));
    }
}
```

Sources: [src/productquantizer.cc:240-249]()

## Trade-offs and Considerations

When using quantization in fastText, consider these trade-offs:

1. **Model Size vs. Accuracy**: Quantization reduces model size significantly but may slightly decrease accuracy
2. **Inference Speed**: Quantized models may have different inference characteristics:
   - Slower on some hardware (due to lookup operations)
   - Faster on others (due to reduced memory bandwidth requirements)
3. **Memory Usage**: Quantized models require significantly less memory, enabling deployment in constrained environments

The optimal quantization parameters (number of subvectors, bits per subvector) depend on your specific use case and accuracy requirements.

---

# Page: Pre-trained Word Vectors

# Pre-trained Word Vectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/crawl-vectors.md](docs/crawl-vectors.md)
- [docs/english-vectors.md](docs/english-vectors.md)
- [docs/language-identification.md](docs/language-identification.md)

</details>



## Purpose and Scope

This document provides detailed information about the pre-trained word vectors available for use with fastText. These vectors are distributed by the fastText team and offer ready-to-use word embeddings for various natural language processing tasks without requiring users to train their own models. For information about training your own word vectors, see [Word Representation Learning](#4.1).

## Overview of Available Pre-trained Vectors

fastText provides extensive pre-trained word vector collections covering:

1. Word vectors for 157 languages trained on Common Crawl and Wikipedia
2. Specialized English word vectors trained on different sources
3. Language identification models

The following diagram illustrates how pre-trained vectors fit into the fastText ecosystem:

```mermaid
flowchart TD
    subgraph "Pre-trained Word Vectors"
        CC["Common Crawl Vectors\n(157 languages)"]
        ENG["English Vectors\n(Wikipedia + News + Common Crawl)"]
        LID["Language Identification Models"]
    end

    subgraph "fastText Usage Scenarios"
        WE["Word Embeddings"]
        TC["Text Classification"]
        LR["Language Recognition"]
        SA["Sentiment Analysis"]
        MT["Machine Translation"]
    end

    subgraph "Integration Methods"
        CLI["Command Line Interface"]
        PY["Python API"]
        HF["HuggingFace Integration"]
    end

    CC --> WE
    CC --> TC
    CC --> MT
    ENG --> WE
    ENG --> TC
    ENG --> SA
    LID --> LR

    WE --> CLI
    WE --> PY
    WE --> HF
    LID --> CLI
    LID --> PY
    LID --> HF
```

Sources: docs/crawl-vectors.md, docs/english-vectors.md, docs/language-identification.md

## Multilingual Word Vectors (157 Languages)

fastText distributes word vectors for 157 languages trained on Common Crawl and Wikipedia data. These models were trained using the CBOW algorithm with position-weights, in dimension 300, with character n-grams of length 5, a window size of 5, and 10 negative samples.

### Technical Specifications

| Parameter | Value |
|-----------|-------|
| Training algorithm | CBOW with position-weights |
| Dimension | 300 |
| Character n-grams | Length 5 |
| Context window | Size 5 |
| Negative samples | 10 |
| Data sources | Common Crawl and Wikipedia |
| Format | Binary (.bin) and text (.vec) |

Sources: docs/crawl-vectors.md

### Downloading Multilingual Vectors

You can download these vectors using command line tools or directly from Python:

#### From Command Line
```bash
$ ./download_model.py en     # English
```

#### From Python
```python
import fasttext.util
fasttext.util.download_model('en', if_exists='ignore')  # English
ft = fasttext.load_model('cc.en.300.bin')
```

Sources: docs/crawl-vectors.md

## English Word Vectors

For English, fastText provides specialized pre-trained word vectors trained on different data sources:

1. Wiki-News vectors (1M words): Trained on Wikipedia 2017, UMBC webbase corpus, and statmt.org news dataset (16B tokens)
2. Common Crawl vectors (2M words): Trained on Common Crawl (600B tokens)

Both collections are available with or without subword information.

Sources: docs/english-vectors.md

## Data Flow and Usage

The following diagram illustrates how pre-trained word vectors are integrated into applications:

```mermaid
flowchart LR
    subgraph "Input Processing"
        Text["Input Text"]
        Load["Load Pre-trained Model"]
        Query["Query Words/Sentences"]
    end

    subgraph "Vector Operations"
        GetVec["get_word_vector()"]
        GetNN["get_nearest_neighbors()"]
        AnalogySolving["Word Analogies"]
        Similarity["Cosine Similarity"]
    end

    subgraph "Applications"
        DocClass["Document Classification"]
        SentAnalysis["Sentiment Analysis"]
        ClusterVis["Cluster Visualization"]
        SemanticSearch["Semantic Search"]
    end

    Text --> Load
    Load --> Query
    Query --> GetVec
    Query --> GetNN
    GetVec --> AnalogySolving
    GetVec --> Similarity
    GetNN --> SemanticSearch
    Similarity --> DocClass
    Similarity --> SentAnalysis
    GetVec --> ClusterVis
```

Sources: docs/crawl-vectors.md, docs/english-vectors.md

## Working with Pre-trained Vectors

### Loading Pre-trained Vectors

Pre-trained vectors are available in both binary (.bin) and text (.vec) formats. Binary models are preferred when you need vectors for out-of-vocabulary words, while text models are more portable.

#### Loading Binary Models

```python
import fasttext
model = fasttext.load_model('cc.en.300.bin')
word_vector = model.get_word_vector('hello')
```

#### Loading Text Vectors

```python
import io

def load_vectors(fname):
    fin = io.open(fname, 'r', encoding='utf-8', newline='\n', errors='ignore')
    n, d = map(int, fin.readline().split())
    data = {}
    for line in fin:
        tokens = line.rstrip().split(' ')
        data[tokens[0]] = map(float, tokens[1:])
    return data
```

Sources: docs/crawl-vectors.md, docs/english-vectors.md

### Dimension Reduction

The pre-trained word vectors have dimension 300, which may be too large for some applications. fastText provides functionality to reduce the dimensionality while preserving most of the information:

#### From Command Line
```bash
$ ./reduce_model.py cc.en.300.bin 100
```

#### From Python
```python
import fasttext
import fasttext.util
ft = fasttext.load_model('cc.en.300.bin')
fasttext.util.reduce_model(ft, 100)
```

Sources: docs/crawl-vectors.md

## HuggingFace Integration

Pre-trained fastText models are available on the Hugging Face Hub for easier integration:

```python
import fasttext
from huggingface_hub import hf_hub_download

model_path = hf_hub_download(repo_id="facebook/fasttext-en-vectors", filename="model.bin")
model = fasttext.load_model(model_path)
```

For language identification:

```python
model_path = hf_hub_download(repo_id="facebook/fasttext-language-identification", filename="model.bin")
model = fasttext.load_model(model_path)
model.predict("Hello, world!")
```

Sources: docs/crawl-vectors.md, docs/language-identification.md

## Technical Implementation Details

The following diagram shows how pre-trained vectors are implemented in the fastText codebase:

```mermaid
flowchart TD
    subgraph "FastText Core"
        FT["FastText Class"]
        Dict["Dictionary"]
        Model["Model"]
        Args["Args"]
    end

    subgraph "Vector Operations"
        Vec["Vector"]
        Matrix["Matrix"]
        Distance["Distance Calculations"]
    end

    subgraph "Pre-trained Vectors"
        BinFormat["Binary Format (.bin)"]
        VecFormat["Text Format (.vec)"]
        VecUtil["Python Vector Utilities"]
    end

    FT --> Dict
    FT --> Model
    Model --> Vec
    Model --> Matrix
    Vec --> Distance
    FT --> BinFormat
    FT --> VecFormat
    Dict --> BinFormat
    Model --> BinFormat
    BinFormat --> VecUtil
    VecFormat --> VecUtil
```

Sources: docs/crawl-vectors.md, docs/english-vectors.md

## Language Support

The pre-trained vectors support 157 languages, including major languages like English, Chinese, Spanish, Arabic, and Hindi, as well as less-resourced languages. For a complete list of supported languages, refer to the multilingual vectors table in the original documentation.

Special tokenization methods were used for different language scripts:
- Chinese: Stanford word segmenter
- Japanese: Mecab
- Vietnamese: UETsegmenter
- Latin, Cyrillic, Hebrew, Greek: Europarl preprocessing tools
- Other languages: ICU tokenizer

Sources: docs/crawl-vectors.md

## Language Identification Models

In addition to word vectors, fastText provides language identification models that can recognize 176 languages:

1. `lid.176.bin`: Higher accuracy model (126MB)
2. `lid.176.ftz`: Compressed model (917KB)
3. `lid218e.bin`: Updated model from the NLLB project (1.2GB)

These models can be used to automatically identify the language of a given text:

```python
model = fasttext.load_model('lid.176.bin')
predictions = model.predict("Hello, world!")
```

Sources: docs/language-identification.md

## Licensing and Citation

The pre-trained word vectors are distributed under the [Creative Commons Attribution-Share-Alike License 3.0](https://creativecommons.org/licenses/by-sa/3.0/).

If you use these word vectors, please cite the appropriate paper:

For multilingual vectors:
```
@inproceedings{grave2018learning,
  title={Learning Word Vectors for 157 Languages},
  author={Grave, Edouard and Bojanowski, Piotr and Gupta, Prakhar and Joulin, Armand and Mikolov, Tomas},
  booktitle={Proceedings of the International Conference on Language Resources and Evaluation (LREC 2018)},
  year={2018}
}
```

For English vectors:
```
@inproceedings{mikolov2018advances,
  title={Advances in Pre-Training Distributed Word Representations},
  author={Mikolov, Tomas and Grave, Edouard and Bojanowski, Piotr and Puhrsch, Christian and Joulin, Armand},
  booktitle={Proceedings of the International Conference on Language Resources and Evaluation (LREC 2018)},
  year={2018}
}
```

Sources: docs/crawl-vectors.md, docs/english-vectors.md

---

# Page: Language Interfaces

# Language Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [python/fasttext_module/fasttext/FastText.py](python/fasttext_module/fasttext/FastText.py)
- [python/fasttext_module/fasttext/pybind/fasttext_pybind.cc](python/fasttext_module/fasttext/pybind/fasttext_pybind.cc)
- [src/autotune.cc](src/autotune.cc)
- [src/autotune.h](src/autotune.h)
- [src/densematrix.cc](src/densematrix.cc)

</details>



This page documents the different programming interfaces available for interacting with the fastText library. FastText provides multiple ways to access its functionality, allowing integration into various applications and workflows. For information about the core functionality that these interfaces expose, see [Core Components](#2).

## Overview of Interfaces

FastText provides three primary interfaces for users to access its functionality:

1. **Command Line Interface (CLI)** - For direct usage from terminal
2. **Python Interface** - For integration with Python applications
3. **WebAssembly Interface** - For browser-based applications

The interfaces share the same underlying C++ implementation but provide different access patterns optimized for their respective environments.

```mermaid
graph TD
    subgraph "User Access Methods"
        CLI["Command Line Interface"]
        PY["Python API"]
        WASM["WebAssembly/JavaScript"]
    end
    
    subgraph "Core Implementation"
        CORE["FastText C++ Core"]
        MODEL["Model Implementation"]
        DICT["Dictionary"]
        MATRIX["Matrix Operations"]
    end
    
    CLI --> CORE
    PY --> CORE
    WASM --> CORE
    
    CORE --> MODEL
    CORE --> DICT
    CORE --> MATRIX
```

Sources: [python/fasttext_module/fasttext/FastText.py:79-393](), [Makefile:23-27]()

## Command Line Interface

While the command line interface is covered in detail in [Command Line Interface](#2.4), it's worth noting that it provides the foundation for the other interfaces. The CLI exposes the core functionality through commands such as:

- `train` - For supervised and unsupervised model training
- `test` - For evaluating model performance
- `predict` - For classifying new text
- `print-vectors` - For retrieving word vectors
- `quantize` - For model compression

All other interfaces provide similar functionality but with programming language-specific idioms.

## Python Interface

The Python interface allows direct integration of fastText into Python applications and workflows. It's implemented using pybind11 to create a bridge between Python and the C++ implementation.

### Installation

The Python interface can be installed via pip:

```
pip install fasttext
```

### Architecture

The Python interface consists of two main components:

1. The Pybind11 binding layer (`fasttext_pybind`) that provides low-level access to C++ functionality
2. The Python wrapper (`FastText.py`) that provides a more Pythonic API

```mermaid
graph TD
    subgraph "Python Application"
        PYAPP["User Code"]
    end
    
    subgraph "Python Interface"
        PY["fasttext Module"]
        FTCLS["_FastText Class"]
        PYBIND["fasttext_pybind"]
    end
    
    subgraph "C++ Implementation"
        CPP["FastText C++"]
        MODEL["Model"]
        DICT["Dictionary"]
    end
    
    PYAPP --> PY
    PY --> FTCLS
    FTCLS --> PYBIND
    PYBIND --> CPP
    CPP --> MODEL
    CPP --> DICT
```

Sources: [python/fasttext_module/fasttext/FastText.py:12-13](), [python/fasttext_module/fasttext/FastText.py:79-89](), [python/fasttext_module/fasttext/pybind/fasttext_pybind.cc:88-528]()

### Key Classes and Methods

The Python interface exposes the following key components:

#### Main Functions

- `train_supervised()` - Train a supervised text classification model
- `train_unsupervised()` - Train word embeddings using CBOW or skipgram models
- `load_model()` - Load a pre-trained model
- `tokenize()` - Split text into tokens using fastText's tokenization

#### _FastText Class

The `_FastText` class (returned by the training and loading functions) provides methods for:

- Model inspection (`get_words()`, `get_labels()`, `get_dimension()`)
- Prediction (`predict()`)
- Vector operations (`get_word_vector()`, `get_sentence_vector()`)
- Model persistence (`save_model()`)
- Evaluation (`test()`)
- Model compression (`quantize()`)

```mermaid
classDiagram
    class FastTextModule {
        +load_model()
        +train_supervised()
        +train_unsupervised()
        +tokenize()
    }
    
    class _FastText {
        -f: fasttext_pybind.fasttext
        +predict()
        +get_word_vector()
        +get_sentence_vector()
        +get_nearest_neighbors()
        +save_model()
        +test()
        +quantize()
    }
    
    FastTextModule --> _FastText : creates
```

Sources: [python/fasttext_module/fasttext/FastText.py:79-393](), [python/fasttext_module/fasttext/FastText.py:443-446](), [python/fasttext_module/fasttext/FastText.py:505-518](), [python/fasttext_module/fasttext/FastText.py:564-607]()

### Example Usage

```python
# Train a supervised classifier
model = fasttext.train_supervised('training_data.txt')

# Predict labels for new text
labels, probabilities = model.predict('example text')

# Get word vectors
word_vector = model.get_word_vector('example')

# Save the model
model.save_model('model.bin')
```

## WebAssembly Interface

The WebAssembly interface enables the use of fastText in web browsers and other JavaScript environments. It compiles the C++ code to WebAssembly, allowing near-native performance in web applications.

### Compilation Process

FastText includes WebAssembly compilation targets in its Makefile, using Emscripten (em++) to generate the WebAssembly module:

```mermaid
graph LR
    CPP["C++ Source Files"] --> EMCC["Emscripten Compiler"]
    EMCC --> WASM["fasttext_wasm.wasm"]
    EMCC --> JS["fasttext_wasm.js"]
    JS --> MODULE["ES6 Module"]
    
    subgraph "Web Application"
        MODULE --> IMPORT["import FastTextModule"]
        IMPORT --> LOAD["Load model"]
        LOAD --> USE["Use FastText"]
    end
```

Sources: [Makefile:23-27](), [Makefile:74-123]()

### Features and Usage

The WebAssembly interface exposes similar functionality to the other interfaces but with JavaScript-specific API patterns:

- Loading models in the browser
- Text prediction and classification
- Word vector operations
- File system simulation for model loading

The WebAssembly interface supports both synchronous and asynchronous operations and includes special handling for UTF-8 encoding.

### WebAssembly-Specific Considerations

- **Memory Management**: The WebAssembly interface uses a simulated filesystem to load models
- **Performance**: While fast, there's some overhead compared to native implementations
- **Size Constraints**: Quantization is particularly important for web applications to reduce model size

## Interface Implementation Architecture

Under the hood, all interfaces share the same core C++ implementation, with interface-specific binding layers:

```mermaid
graph TD
    subgraph "Interfaces"
        CLI["Command Line Interface"]
        PYMAIN["Python Module"]
        WASM["WebAssembly Module"]
    end
    
    subgraph "Binding Layers"
        MAIN["main.cc"]
        PYBIND["fasttext_pybind.cc"]
        WASMWRAP["fasttext_wasm.cc"]
    end
    
    subgraph "Core Implementation"
        FASTTEXT["FastText Class"]
        MODEL["Model"]
        DICT["Dictionary"]
        MATRIX["Matrix Operations"]
        AUTOTUNE["Autotune"]
    end
    
    CLI --> MAIN
    PYMAIN --> PYBIND
    WASM --> WASMWRAP
    
    MAIN --> FASTTEXT
    PYBIND --> FASTTEXT
    WASMWRAP --> FASTTEXT
    
    FASTTEXT --> MODEL
    FASTTEXT --> DICT
    FASTTEXT --> MATRIX
    FASTTEXT --> AUTOTUNE
```

Sources: [python/fasttext_module/fasttext/pybind/fasttext_pybind.cc:88-528](), [Makefile:65-123](), [src/autotune.h:42-87]()

### Common API Patterns

All interfaces follow similar API patterns:

1. **Initialization** - Creating or loading a model
2. **Training** - Training a new model with specific parameters
3. **Prediction** - Using the model for classification or vector retrieval
4. **Persistence** - Saving and loading models
5. **Evaluation** - Testing model performance

### API Method Mapping

The following table shows how key operations map across interfaces:

| Operation | CLI Command | Python Method | WebAssembly Method |
|-----------|-------------|---------------|-------------------|
| Train supervised | `train` | `train_supervised()` | `train()` |
| Train word vectors | `train` | `train_unsupervised()` | `train()` |
| Predict | `predict` | `predict()` | `predict()` |
| Get word vector | `print-vectors` | `get_word_vector()` | `getWordVector()` |
| Save model | N/A (output param) | `save_model()` | `saveModel()` |
| Load model | N/A (input param) | `load_model()` | `loadModel()` |
| Quantize | `quantize` | `quantize()` | `quantize()` |

## Performance Considerations

The different interfaces have varying performance characteristics:

- **CLI**: Fastest execution with lowest overhead
- **Python**: Small overhead due to binding layer, but convenient for data science workflows
- **WebAssembly**: Some performance penalty due to browser environment, but enables client-side execution

Model quantization is available in all interfaces and is particularly important for the WebAssembly interface to reduce download size and memory usage in browser environments.

Sources: [src/autotune.cc:298-375](), [python/fasttext_module/fasttext/FastText.py:333-365]()

## Interface Evolution

The interfaces have evolved over time, with some legacy functions being deprecated in favor of new patterns:

- In Python, the legacy functions `cbow()`, `skipgram()`, and `supervised()` have been replaced with `train_unsupervised()` and `train_supervised()`
- The WebAssembly interface has evolved to support modern ES6 module patterns

Sources: [python/fasttext_module/fasttext/FastText.py:609-624]()

---

# Page: Python Interface

# Python Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/doc/examples/train_supervised.py](python/doc/examples/train_supervised.py)
- [python/fasttext_module/fasttext/FastText.py](python/fasttext_module/fasttext/FastText.py)
- [python/fasttext_module/fasttext/pybind/fasttext_pybind.cc](python/fasttext_module/fasttext/pybind/fasttext_pybind.cc)
- [src/autotune.cc](src/autotune.cc)
- [src/autotune.h](src/autotune.h)

</details>



The Python Interface for fastText provides a convenient way to access the library's functionality through Python. This document explains how to use the Python API to train models, load pre-trained models, get word vectors, make predictions, and utilize other fastText features. For information about the command-line interface, see [Command Line Interface](#2.4).

## Overview

The fastText Python interface wraps the core C++ implementation using pybind11, offering most of the functionality available in the command-line tool while allowing integration with Python applications. The interface supports both supervised learning (text classification) and unsupervised learning (word representations) tasks.

```mermaid
graph TD
    subgraph "Python Interface"
        PythonAPI["Python API"]
        TrainFunctions["Training Functions"]
        LoadModel["load_model()"]
        FastTextClass["_FastText Class"]
        MeterClass["_Meter Class"]
    end
    
    subgraph "C++ Implementation"
        CPPFastText["fasttext::FastText"]
        CPPMatrix["Matrix Operations"]
        CPPModel["Model"]
        CPPDictionary["Dictionary"]
        CPPMeter["Meter"]
    end
    
    PythonAPI --> TrainFunctions
    PythonAPI --> LoadModel
    TrainFunctions --> FastTextClass
    LoadModel --> FastTextClass
    FastTextClass --> MeterClass
    
    FastTextClass -- "pybind11" --> CPPFastText
    CPPFastText --> CPPMatrix
    CPPFastText --> CPPModel
    CPPFastText --> CPPDictionary
    MeterClass -- "pybind11" --> CPPMeter
```

Sources: [python/fasttext_module/fasttext/FastText.py:12-13](), [python/fasttext_module/fasttext/pybind/fasttext_pybind.cc:13-15]()

## Installation

The fastText Python module can be installed using pip:

```
pip install fasttext
```

## Core Components

The Python interface consists of several key components:

```mermaid
classDiagram
    class "_FastText" {
        +predict()
        +get_word_vector()
        +get_sentence_vector()
        +test()
        +quantize()
        +get_nearest_neighbors()
    }
    
    class "_Meter" {
        +score_vs_true()
        +precision_recall_curve()
        +precision_at_recall()
        +recall_at_precision()
    }
    
    class "Training Functions" {
        +train_supervised()
        +train_unsupervised()
    }
    
    class "Utility Functions" {
        +load_model()
        +tokenize()
    }
    
    "Training Functions" --> "_FastText": creates
    "Utility Functions" --> "_FastText": creates/uses
    "_FastText" --> "_Meter": creates
```

Sources: [python/fasttext_module/fasttext/FastText.py:79-394](), [python/fasttext_module/fasttext/FastText.py:26-77](), [python/fasttext_module/fasttext/FastText.py:443-446](), [python/fasttext_module/fasttext/FastText.py:505-606]()

### _FastText Class

The `_FastText` class is the central class of the Python interface. It's not intended to be instantiated directly but is returned by functions like `load_model()`, `train_supervised()`, and `train_unsupervised()`. This class provides methods for working with fastText models.

Key methods include:

| Method | Description |
|--------|-------------|
| `predict()` | Predicts labels for text |
| `get_word_vector()` | Gets vector representation of a word |
| `get_sentence_vector()` | Gets vector representation of a sentence |
| `test()` | Evaluates model on test data |
| `quantize()` | Reduces model size |
| `get_nearest_neighbors()` | Finds similar words |

Sources: [python/fasttext_module/fasttext/FastText.py:79-394]()

### _Meter Class

The `_Meter` class provides evaluation metrics for fastText models, particularly for supervised learning tasks. It's created by the `get_meter()` method of the `_FastText` class.

Key methods include:

| Method | Description |
|--------|-------------|
| `score_vs_true()` | Returns scores and true values |
| `precision_recall_curve()` | Returns precision/recall curve |
| `precision_at_recall()` | Calculates precision at given recall |
| `recall_at_precision()` | Calculates recall at given precision |

Sources: [python/fasttext_module/fasttext/FastText.py:26-77]()

## Training Models

The Python interface provides two main functions for training models:

### Training a Supervised Model (Text Classification)

Use `train_supervised()` to train a text classification model:

```python
import fasttext

model = fasttext.train_supervised(
    input="training_data.txt",      # Training file
    lr=0.5,                         # Learning rate
    epoch=25,                       # Number of epochs
    wordNgrams=2,                   # Use word n-grams up to length 2
    dim=100,                        # Word vector dimension
    loss="softmax"                  # Loss function
)
```

The training file should contain one example per line with labels prefixed by `__label__`:

```
__label__cooking How do I cook a perfect steak?
__label__sports Who won the last World Cup?
```

Sources: [python/fasttext_module/fasttext/FastText.py:505-562](), [python/doc/examples/train_supervised.py:29-31]()

### Training an Unsupervised Model (Word Embeddings)

Use `train_unsupervised()` to train a word embedding model:

```python
import fasttext

model = fasttext.train_unsupervised(
    input="training_data.txt",      # Training file
    model="skipgram",               # Model type: skipgram or cbow
    lr=0.05,                        # Learning rate
    dim=100,                        # Word vector dimension
    ws=5,                           # Context window size
    epoch=5,                        # Number of epochs
    minCount=5                      # Minimum word count
)
```

The training file should contain plain text, with one sentence per line.

Sources: [python/fasttext_module/fasttext/FastText.py:565-606]()

## Training Parameters

The training functions accept several parameters to control the training process:

| Parameter | Description | Default (Supervised) | Default (Unsupervised) |
|-----------|-------------|----------------------|------------------------|
| input | Training file path | Required | Required |
| lr | Learning rate | 0.1 | 0.05 |
| dim | Embedding dimension | 100 | 100 |
| epoch | Number of training epochs | 5 | 5 |
| minCount | Min. word frequency threshold | 1 | 5 |
| wordNgrams | Max. length of word n-grams | 1 | 1 |
| loss | Loss function (ns/hs/softmax/ova) | softmax | ns |
| model | Model type (for unsupervised) | - | skipgram |
| ws | Context window size | 5 | 5 |
| minn | Min. length of char n-grams | 0 | 3 |
| maxn | Max. length of char n-grams | 0 | 6 |
| thread | Number of threads | multiprocessing.cpu_count() - 1 | multiprocessing.cpu_count() - 1 |

Sources: [python/fasttext_module/fasttext/FastText.py:447-474](), [python/fasttext_module/fasttext/FastText.py:518-529]()

## Working with Trained Models

### Loading a Model

Load a pre-trained model using `load_model()`:

```python
import fasttext

model = fasttext.load_model("model.bin")
```

Sources: [python/fasttext_module/fasttext/FastText.py:443-446]()

### Making Predictions

Use the `predict()` method to classify text:

```python
labels, probabilities = model.predict("What's the recipe for lasagna?")
```

The method returns a tuple containing:
1. A list of predicted labels
2. A numpy array of corresponding probabilities

You can also predict for multiple texts at once:

```python
texts = ["What's the recipe for lasagna?", "Who won the game?"]
labels, probabilities = model.predict(texts)
```

Sources: [python/fasttext_module/fasttext/FastText.py:195-239]()

### Word Vectors

Get vector representations of words and sentences:

```python
# Get word vector
word_vector = model.get_word_vector("apple")  # numpy array

# Get sentence vector
sentence_vector = model.get_sentence_vector("I like apples")  # numpy array
```

Sources: [python/fasttext_module/fasttext/FastText.py:131-151]()

### Word Similarity and Analogies

Find similar words and solve analogies:

```python
# Find nearest neighbors to a word
neighbors = model.get_nearest_neighbors("apple", k=10)
# Returns [(0.9, "fruit"), (0.8, "orange"), ...]

# Solve analogies: king - man + woman = ?
analogies = model.get_analogies("king", "man", "woman", k=5)
# Returns [(0.9, "queen"), ...]
```

Sources: [python/fasttext_module/fasttext/FastText.py:153-157]()

## Model Evaluation

### Basic Evaluation

Evaluate a trained supervised model:

```python
# Returns (number of examples, precision, recall)
result = model.test("test_data.txt")
```

For more detailed evaluation by label:

```python
# Returns a dictionary with metrics per label
result = model.test_label("test_data.txt")
# {"__label__cooking": {"precision": 0.8, "recall": 0.75, "f1score": 0.77}}
```

Sources: [python/fasttext_module/fasttext/FastText.py:313-326]()

### Advanced Metrics

For more detailed metrics, use the `get_meter()` method:

```python
meter = model.get_meter("test_data.txt")

# Get precision-recall curve
precision, recall = meter.precision_recall_curve()

# Get precision at specific recall for a label
precision = meter.precision_at_recall(0.9, "__label__cooking")

# Get scores vs true values for analysis
scores, true_values = meter.score_vs_true("__label__cooking")
```

Sources: [python/fasttext_module/fasttext/FastText.py:328-331]()

## Advanced Features

### Model Quantization

Reduce model size with quantization:

```python
# Quantize the model
model.quantize(
    input="training_data.txt",  # Optional retraining data
    qnorm=True,                # Quantize normalization
    retrain=True,              # Retrain on data
    cutoff=100000              # Vocabulary cutoff
)

# Save the quantized model
model.save_model("model.ftz")
```

Quantization can reduce model size by up to 10x with minimal performance impact.

Sources: [python/fasttext_module/fasttext/FastText.py:333-365](), [python/doc/examples/train_supervised.py:41-43]()

### Automatic Hyperparameter Tuning

The Python interface supports automatic hyperparameter tuning for supervised models by setting autotune parameters:

```python
model = fasttext.train_supervised(
    input="training_data.txt",
    autotuneValidationFile="validation_data.txt",
    autotuneDuration=300,  # 5 minutes
    autotuneMetric="f1"    # Optimize for F1 score
)
```

This will automatically search for optimal hyperparameters based on validation data.

Sources: [python/fasttext_module/fasttext/FastText.py:470-473](), [src/autotune.cc:208-476]()

### Data Flow in Python Interface

The following diagram illustrates how data flows through the Python interface:

```mermaid
flowchart TD
    subgraph "Python Code"
        Training["Train Function Call"]
        Loading["Load Model"]
        Predict["Predict"]
        GetVectors["Get Vectors"]
    end
    
    subgraph "Python Interface"
        PyFastText["_FastText Instance"]
        PyArgs["Args Configuration"]
    end
    
    subgraph "C++ Implementation"
        CppFastText["fasttext::FastText"]
        Model["Model"]
        Dictionary["Dictionary"]
        InputMatrix["Input Matrix"]
        OutputMatrix["Output Matrix"]
    end
    
    Training --> PyArgs
    PyArgs --> PyFastText
    Loading --> PyFastText
    
    PyFastText --> CppFastText
    
    CppFastText --> Model
    CppFastText --> Dictionary
    Model --> InputMatrix
    Model --> OutputMatrix
    
    PyFastText --> Predict
    PyFastText --> GetVectors
```

Sources: [python/fasttext_module/fasttext/FastText.py:90-96](), [python/fasttext_module/fasttext/pybind/fasttext_pybind.cc:158-169]()

## Complete Usage Example

Here's a complete example showing how to train a model, evaluate it, and use it for predictions:

```python
import fasttext

# Train a supervised model
model = fasttext.train_supervised(
    input="training_data.txt",
    lr=0.5,
    epoch=25,
    wordNgrams=2,
    dim=100,
    loss="softmax"
)

# Evaluate the model
precision, recall = model.test("test_data.txt")[1:3]
print(f"Precision: {precision:.3f}, Recall: {recall:.3f}")

# Make predictions
text = "What's the recipe for apple pie?"
labels, probs = model.predict(text, k=2)  # Get top 2 labels
for label, prob in zip(labels, probs):
    print(f"{label}: {prob:.3f}")

# Save the model
model.save_model("recipe_classifier.bin")

# Quantize the model to reduce size
model.quantize(qnorm=True, retrain=True, cutoff=100000)
model.save_model("recipe_classifier.ftz")
```

Sources: [python/doc/examples/train_supervised.py:1-44]()

## API Differences from Command Line

While the Python API covers most functionality of the command-line interface, there are some differences in how they're used:

| Command Line | Python API |
|--------------|------------|
| `fasttext supervised` | `fasttext.train_supervised()` |
| `fasttext skipgram/cbow` | `fasttext.train_unsupervised(model="skipgram"/"cbow")` |
| `fasttext predict` | `model.predict()` |
| `fasttext print-word-vectors` | `model.get_word_vector()` |
| `fasttext quantize` | `model.quantize()` |
| `fasttext test` | `model.test()` |

Sources: [python/fasttext_module/fasttext/FastText.py:609-624]()

## Error Handling

The Python interface provides clear error messages for common issues:

- Attempting to access vectors from a quantized model
- Providing input with newlines to the predict function
- Unknown labels or words
- Exceeding model size constraints during quantization

Best practices include checking if a word exists in the model before trying to get its vector:

```python
if word in model:
    vector = model[word]  # Shorthand for model.get_word_vector(word)
```

Sources: [python/fasttext_module/fasttext/FastText.py:241-248](), [python/fasttext_module/fasttext/FastText.py:388-392]()

This documentation covers the essential aspects of the fastText Python interface, enabling you to effectively use fastText in your Python applications for text classification, word embeddings, and other natural language processing tasks.

---

# Page: WebAssembly Interface

# WebAssembly Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [src/densematrix.cc](src/densematrix.cc)

</details>



This document provides technical details on the WebAssembly interface for fastText, which enables the library to run directly in web browsers. For information about other language interfaces, see [Language Interfaces](#6) and [Python Interface](#6.1).

## Overview

The WebAssembly interface allows fastText to be used in web browser environments by compiling the core C++ codebase to WebAssembly (WASM). This enables text classification, word vector operations, and other fastText functionality to be executed client-side without requiring server roundtrips.

```mermaid
flowchart TD
    subgraph "FastText WebAssembly Interface"
        A["FastTextModule"] --> B["FastText Class"]
        B --> C1["Prediction"]
        B --> C2["Word Vectors"]
        B --> C3["Text Classification"]
        B --> C4["Model Loading"]
    end
    
    subgraph "Web Application"
        D["JavaScript Code"] --> A
        E["User Interface"] --> D
        A --> F["Model Files"]
    end
```

Sources: [Makefile:23-26](), [Makefile:75-77]()

## Compilation Process

fastText is compiled to WebAssembly using the Emscripten compiler toolchain. The compilation process converts the C++ codebase to WebAssembly bytecode with a JavaScript wrapper, exposed as an ES6 module named `FastTextModule`.

```mermaid
flowchart LR
    A["C++ Source Files"] --> B["Emscripten Compiler\n(em++)"]
    B --> C["WASM Bytecode\n(.wasm file)"]
    B --> D["JavaScript Wrapper\n(.js file)"]
    C --> E["fasttext_wasm.wasm"]
    D --> F["fasttext_wasm.js"]
    
    subgraph "Input"
        G1["fasttext.cc"]
        G2["model.cc"]
        G3["dictionary.cc"]
        G4["fasttext_wasm.cc"] 
    end
    
    G1 --> A
    G2 --> A
    G3 --> A
    G4 --> A
```

Sources: [Makefile:75-77](), [Makefile:80-123]()

## Build Configuration

The WebAssembly build is configured in the Makefile with specific flags to ensure compatibility with browser environments. Key build parameters include:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| WASM | 1 | Produces WebAssembly output (vs asm.js) |
| ALLOW_MEMORY_GROWTH | 1 | Enables dynamic memory allocation |
| MODULARIZE | 1 | Creates a modular output with exports |
| EXPORT_ES6 | 1 | Exports as an ES6 module |
| EXPORT_NAME | "FastTextModule" | Names the exported module |
| FORCE_FILESYSTEM | 1 | Includes virtual filesystem support |
| DISABLE_EXCEPTION_CATCHING | 0 | Enables JavaScript exception handling |

Sources: [Makefile:76]()

## Building the WebAssembly Module

To build the WebAssembly module, the following make targets are provided:

```
make wasm       # Standard WebAssembly build
make wasmdebug  # Debug build with additional information
```

These commands generate two main output files in the `webassembly` directory:
- `fasttext_wasm.js`: JavaScript wrapper code
- `fasttext_wasm.wasm`: WebAssembly binary

Sources: [Makefile:23-26](), [Makefile:122-123]()

## WebAssembly Adaptations

Several adaptations were required to make fastText compatible with WebAssembly:

1. Multi-threading limitations:
   - WebAssembly does not support `std::thread`, so single-threaded fallbacks are used where necessary

2. File system access:
   - A virtual file system is used to simulate file operations

```mermaid
flowchart TD
    A["JavaScript Application"] --> B["FastTextModule"]
    B --> C["Emscripten\nVirtual File System"]
    B --> D["fastText Core"]
    
    subgraph "Browser Sandbox"
        C --> E["Virtual Files\n(model, dictionary, etc.)"]
    end
    
    F["File Upload"] --> G["FileReader API"] --> C
    H["Model Download"] --> C
```

Sources: [densematrix.cc:58-61](), [Makefile:76]()

## Using the WebAssembly Interface

### Importing the Module

The WebAssembly module is exported as an ES6 module that can be imported in modern JavaScript:

```javascript
import FastTextModule from './fasttext_wasm.js';

// Initialize the module
const fastText = await FastTextModule();
```

### Loading Models

Models can be loaded through the virtual file system:

```javascript
// Assume modelData is an ArrayBuffer containing the model
fastText.FS.writeFile('model.bin', new Uint8Array(modelData));

// Load the model
const model = new fastText.FastText();
model.loadModel('model.bin');
```

### Text Classification

Once a model is loaded, it can be used for text classification:

```javascript
// Get predictions for a text
const predictions = model.predict(text, 5); // Top 5 predictions
```

### Working with Word Vectors

```javascript
// Get vector for a word
const wordVector = model.getWordVector("example");

// Get sentence vector
const sentenceVector = model.getSentenceVector("this is an example sentence");
```

Sources: [Makefile:76]()

## API Structure

The WebAssembly interface exposes the core fastText functionality through a JavaScript API.

```mermaid
classDiagram
    class "FastTextModule" {
        +FastText
        +FS
        +addOnPostRun()
    }
    
    class "FastText" {
        +loadModel(path)
        +predict(text, k)
        +getWordVector(word)
        +getSentenceVector(text)
        +getWords()
        +getLabels()
    }
    
    class "FS" {
        +writeFile(path, data)
        +readFile(path)
        +mkdir(path)
        +mount(type, opts, mountpoint)
    }
    
    "FastTextModule" --> "FastText"
    "FastTextModule" --> "FS"
```

Sources: [Makefile:76]()

## WebAssembly-Specific Limitations

When using fastText through WebAssembly, be aware of these limitations:

1. **Performance**: While WebAssembly is fast for a browser environment, it's typically slower than native execution
   
2. **Memory Usage**: Browser memory limitations may impact performance with large models

3. **Single-threaded Operation**: Multi-threading capabilities are limited or unavailable:
   - The `uniform` method in `DenseMatrix` defaults to single-threaded execution in WebAssembly
   
4. **File System Access**: All file operations must use the Emscripten virtual file system

Sources: [densematrix.cc:58-61]()

## Technical Implementation Details

The WebAssembly build compiles all fastText components into individual bytecode files before linking them together. The components include:

- Core fastText functionality (`fasttext.bc`)
- Matrix operations (`matrix.bc`, `densematrix.bc`, `quantmatrix.bc`)
- Dictionary management (`dictionary.bc`)
- Model architecture (`model.bc`)
- Loss functions (`loss.bc`)
- Utilities and helpers (`utils.bc`, `meter.bc`)

The compilation specifically includes binding code that exposes the C++ interfaces to JavaScript using Emscripten's binding system (`--bind` flag).

Sources: [Makefile:80-123]()

## Integration with Web Frameworks

The fastText WebAssembly module can be integrated with various web frameworks:

```mermaid
flowchart TD
    A["fastText WebAssembly Module"] --> B1["React Application"]
    A --> B2["Vue.js Application"]
    A --> B3["Angular Application"]
    A --> B4["Plain JavaScript"]
    
    B1 --> C1["React Component"]
    B2 --> C2["Vue Component"]
    B3 --> C3["Angular Component"]
    B4 --> C4["DOM Manipulation"]
    
    subgraph "Examples"
        C1 --> D1["Text Classification UI"]
        C2 --> D2["Language Detection"]
        C3 --> D3["Recommendation Engine"]
        C4 --> D4["Word Similarity Tool"]
    end
```

Sources: [Makefile:76]()

## Conclusion

The WebAssembly interface enables fastText to be used directly in web browsers, extending its reach beyond traditional server environments. While there are some performance trade-offs and limitations, it allows for powerful text processing capabilities to be implemented client-side.

For more advanced use cases or better performance, consider using the [Python Interface](#6.1) or the native C++ implementation through the [Command Line Interface](#2.4).

---

# Page: Utilities and Tools

# Utilities and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [alignment/README.md](alignment/README.md)
- [alignment/unsup_align.py](alignment/unsup_align.py)
- [alignment/unsup_multialign.py](alignment/unsup_multialign.py)
- [src/utils.cc](src/utils.cc)
- [src/utils.h](src/utils.h)

</details>



This page documents the utility functions and tools provided with the fastText library. These components support core operations throughout the codebase and include standalone tools for specialized tasks like multilingual word embedding alignment.

For information about the core components of fastText, see [Core Components](#2). For details about the Python interface, see [Python Interface](#6.1).

## Core Utilities

The fastText codebase includes a set of core utility functions that support various operations throughout the library. These utilities are primarily defined in the `utils` namespace.

```mermaid
graph TD
    subgraph "Utils Namespace"
        A["fasttext::utils"]
        A --> B["File Operations"]
        A --> C["Container Operations"]
        A --> D["Time Measurement"]
        A --> E["Display Utilities"]
        A --> F["Other Utilities"]
    
        B --> B1["size(std::ifstream&)"]
        B --> B2["seek(std::ifstream&, int64_t)"]
    
        C --> C1["contains<T>(vector, value)"]
        C --> C2["containsSecond<T1,T2>(vector, value)"]
    
        D --> D1["getDuration(start, end)"]
    
        E --> E1["ClockPrint"]
    
        F --> F1["compareFirstLess()"]
        F --> F2["FASTTEXT_DEPRECATED macro"]
    end
```

Sources: [src/utils.h](), [src/utils.cc]()

### File Operations

These utilities handle file I/O operations:

| Function | Purpose | File Reference |
|----------|---------|----------------|
| `size(std::ifstream& ifs)` | Gets the size of a file stream | [src/utils.cc:18-21]() |
| `seek(std::ifstream& ifs, int64_t pos)` | Seeks to a position in a file stream | [src/utils.cc:23-26]() |

These functions are used throughout the codebase when loading models and text files.

Sources: [src/utils.h:33-35](), [src/utils.cc:18-26]()

### Container Operations

Template functions for working with standard containers:

| Function | Purpose | File Reference |
|----------|---------|----------------|
| `contains<T>(const std::vector<T>&, const T&)` | Checks if a vector contains a specific value | [src/utils.h:37-41]() |
| `containsSecond<T1,T2>(const std::vector<std::pair<T1,T2>>&, const T2&)` | Checks if a vector of pairs contains a specific value in the second position | [src/utils.h:43-53]() |

These functions simplify common container operations used in dictionary lookups and prediction handling.

Sources: [src/utils.h:37-53]()

### Time Measurement and Display

Utilities for measuring and displaying time durations:

| Utility | Purpose | File Reference |
|---------|---------|----------------|
| `getDuration(start, end)` | Calculates duration between two time points | [src/utils.cc:28-33]() |
| `ClockPrint` | Formats duration in hours, minutes, and seconds | [src/utils.cc:35-45]() |

The `ClockPrint` class is particularly useful for formatting time estimates during training and is used in progress reporting.

Sources: [src/utils.h:55-66](), [src/utils.cc:28-45]()

### Other Utilities

Additional utility functions and definitions:

| Utility | Purpose | File Reference |
|---------|---------|----------------|
| `compareFirstLess()` | Compares the first element of a pair with a value | [src/utils.cc:47-49]() |
| `FASTTEXT_DEPRECATED` | Cross-platform macro for marking deprecated functions | [src/utils.h:19-25]() |
| `Predictions` | Type alias for `std::vector<std::pair<real, int32_t>>` representing prediction results | [src/utils.h:29]() |

Sources: [src/utils.h:19-29](), [src/utils.cc:47-49]()

## Word Embedding Alignment Tools

FastText provides specialized tools for aligning word embeddings across different languages. These tools are implemented in Python and are located in the `alignment` directory.

```mermaid
flowchart TD
    subgraph "Embedding Alignment Tools"
        A["Alignment Methods"]
        A --> B["Supervised Alignment\n(align.py)"]
        A --> C["Unsupervised Alignment\n(unsup_align.py)"]
        A --> D["Multilingual Alignment\n(unsup_multialign.py)"]
        
        subgraph "Core Functions"
            E["Optimization Algorithms"]
            F["Distance Metrics"]
            G["Matrix Operations"]
            
            E --> E1["align()"]
            E --> E2["convex_init()"]
            
            F --> F1["GWmatrix()"]
            F --> F2["rcsls()"]
            
            G --> G1["procrustes()"]
            G --> G2["sinkhorn()"]
        end
        
        B --> E
        C --> E
        C --> F
        C --> G
        D --> E
        D --> F
        D --> G
    end
```

Sources: [alignment/README.md](), [alignment/unsup_align.py](), [alignment/unsup_multialign.py]()

### Supervised Alignment

The supervised alignment method uses a bilingual lexicon to learn mappings between word embeddings in different languages.

Key features:
- Uses a retrieval criterion for learning bilingual word mappings
- Requires a supervised bilingual lexicon
- Implemented in `align.py` (referenced in README but not provided in the files)

Sources: [alignment/README.md:11-41]()

### Unsupervised Alignment

The unsupervised alignment method aligns word embeddings from two languages without requiring supervision.

```mermaid
flowchart LR
    A["unsup_align.py"] --> B["Load Embeddings"]
    B --> C["Compute Initial Mapping\nwith convex_init()"]
    C --> D["Refine Mapping\nwith align()"]
    D --> E["Evaluate Accuracy"]
    E --> F["Save Aligned Embeddings"]
    
    subgraph "Key Functions"
        G["convex_init(X, Y, niter, reg)"]
        H["align(X, Y, R, lr, bsz, nepoch)"]
        I["objective(X, Y, R)"]
    end
```

Key components:
- Uses Wasserstein Procrustes algorithm
- Implemented in `unsup_align.py`
- Uses Python Optimal Transport (POT) toolbox
- Main functions:
  - `objective()`: Computes objective value for alignment optimization
  - `align()`: Main algorithm for aligning embeddings
  - `convex_init()`: Initializes alignment with convex relaxation

Sources: [alignment/README.md:42-53](), [alignment/unsup_align.py]()

### Multilingual Alignment

The multilingual alignment tool aligns multiple languages to a common space without supervision.

```mermaid
flowchart TD
    A["unsup_multialign.py"] --> B["Load Embeddings"]
    B --> C["Initial Mapping with\nGromov-Wasserstein"]
    C --> D["Optimize L2 Loss"]
    D --> E["Optimize RCSLS Loss"]
    E --> F["Save Alignment Matrices"]
    
    subgraph "Key Functions"
        G["gromov_wasserstein()"]
        H["align()"]
        I["rcsls()"]
        J["getknn()"]
    end
```

Key components:
- Aligns multiple languages simultaneously to a common space
- Implemented in `unsup_multialign.py`
- Uses Python Optimal Transport (POT) toolbox
- Main functions:
  - `gromov_wasserstein()`: Computes Gromov-Wasserstein alignment
  - `align()`: Main algorithm for aligning multiple embeddings
  - `rcsls()`: Computes Relaxed Cross-domain Similarity Local Scaling loss
  - `getknn()`: Gets k-nearest neighbors for RCSLS computation

Sources: [alignment/README.md:54-67](), [alignment/unsup_multialign.py]()

## Using the Word Alignment Tools

The alignment tools can be used to align fastText word embeddings across different languages. The resulting aligned embeddings enable cross-lingual applications such as dictionary induction and cross-lingual information retrieval.

Example usage is provided in the `example.sh` script mentioned in the README.

Pre-aligned Wikipedia fastText embeddings produced using these tools are available on the fastText website: [https://fasttext.cc/docs/en/aligned-vectors.html](https://fasttext.cc/docs/en/aligned-vectors.html)

Sources: [alignment/README.md:1-27]()

## Integration with the FastText System

The utilities and tools fit into the overall fastText architecture as follows:

```mermaid
graph TD
    subgraph "fastText System"
        A["FastText"]
        
        A --> B["Core Components"]
        A --> C["Utilities and Tools"]
        
        B --> B1["Dictionary\n(dictionary.{h,cc})"]
        B --> B2["Model\n(model.{h,cc})"]
        B --> B3["Matrix Operations\n(matrix.{h,cc})"]
        
        C --> C1["Core Utilities\n(utils.{h,cc})"]
        C --> C2["Alignment Tools\n(alignment/*)"]
        
        C1 --"Used by"--> B1
        C1 --"Used by"--> B2
        C1 --"Used by"--> B3
        
        B1 --"Provides data for"--> C2
        B3 --"Provides embeddings for"--> C2
    end
```

The core utilities are used throughout the fastText codebase to support common operations like file handling and time measurement. The alignment tools provide post-processing capabilities for word embeddings learned by the main fastText models.

Sources: [src/utils.h](), [src/utils.cc](), [alignment/README.md]()

For more information about word representation learning, see [Word Representation Learning](#4.1). For information about utility functions used in the command-line interface, see [Command Line Interface](#2.4).

---

# Page: Word Alignment Tools

# Word Alignment Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [alignment/README.md](alignment/README.md)
- [alignment/unsup_align.py](alignment/unsup_align.py)
- [alignment/unsup_multialign.py](alignment/unsup_multialign.py)

</details>



## Purpose and Scope

The Word Alignment Tools provide functionality for aligning word embeddings across different languages, enabling cross-lingual applications of fastText embeddings. These tools allow for mapping word vectors from different language spaces into a shared semantic space, making it possible to perform cross-lingual word similarity, translation, and other multilingual NLP tasks.

The alignment tools are separate from the core fastText training functionality (see [Training Algorithms](#4)) and operate as post-processing utilities on pre-trained word embeddings.

Sources: [alignment/README.md:1-5]()

## Alignment Methods Overview

The fastText repository provides multiple methods for aligning word embeddings across languages:

```mermaid
flowchart TD
    subgraph "Word Alignment Tools"
        A["Word Embeddings Alignment"]
        A --> B["Supervised Alignment"]
        A --> C["Unsupervised Alignment"]
        C --> D["Bilingual Alignment"]
        C --> E["Multilingual Alignment"]
    end
    
    B -->|"Uses"| F["Bilingual Lexicon"]
    D -->|"Uses"| G["Wasserstein Procrustes"]
    E -->|"Uses"| H["Hyperalignment"]
    
    B -.->|"produces"| I["Aligned Word Vectors"]
    D -.->|"produces"| I
    E -.->|"produces"| I
```

Sources: [alignment/README.md:11-20]()

### Supervised Alignment

Supervised alignment uses a bilingual lexicon (a list of word pairs in two languages) as supervision for learning the mapping between embedding spaces. This approach is implemented in the `align.py` script.

Key features:
- Requires a pre-existing bilingual dictionary
- Higher accuracy when good quality supervision is available
- Based on the approach described in "Loss in Translation: Learning Bilingual Word Mapping with a Retrieval Criterion" by Joulin et al.

Sources: [alignment/README.md:11-14](), [alignment/README.md:30-41]()

### Unsupervised Alignment

Unsupervised alignment methods do not require a bilingual lexicon, making them applicable to language pairs where such resources are scarce.

#### Bilingual Unsupervised Alignment

The `unsup_align.py` script implements unsupervised bilingual alignment using the Wasserstein Procrustes approach. This method aligns word embeddings from two languages without supervision.

Main components of the implementation:

```mermaid
flowchart TB
    A["Source Embeddings"] --> B["convex_init()"]
    C["Target Embeddings"] --> B
    B -->|"Initial Mapping R0"| D["align()"]
    A --> D
    C --> D
    D -->|"Refined Mapping R"| E["Aligned Embeddings"]
    
    subgraph "align() Process"
        F["Sample Mini-batch"] --> G["Compute OT on Mini-batch"]
        G --> H["Compute Gradient"]
        H --> I["Update Mapping"]
        I --> J["Project to Orthogonal Matrix"]
        J -->|"Repeat"| F
    end
```

Key aspects:
- Uses optimal transport (Sinkhorn algorithm) for computing soft alignments
- Employs an iterative refinement process with projection onto orthogonal matrices
- Initializes with a convex relaxation approach

Sources: [alignment/unsup_align.py:40-60](), [alignment/unsup_align.py:63-78](), [alignment/README.md:16-18](), [alignment/README.md:43-53]()

#### Multilingual Unsupervised Alignment

The `unsup_multialign.py` script extends the unsupervised approach to align multiple languages simultaneously to a common semantic space.

Key features:
- Aligns multiple languages to a common space without requiring parallel data
- Uses a pivot language (typically English) as reference
- Implements the approach described in "Unsupervised Hyperalignment for Multilingual Word Embeddings" by Alaux et al.
- Optimizes two objectives sequentially: an L2 loss and the RCSLS loss

Sources: [alignment/unsup_multialign.py:74-152](), [alignment/README.md:19-20](), [alignment/README.md:56-67]()

## Technical Implementation

### Core Algorithm Components

The alignment tools employ several key technical components:

1. **Procrustes Analysis**: For finding the optimal orthogonal transformation between two embedding spaces
2. **Optimal Transport**: Used for computing soft alignments between embeddings (implemented via the Sinkhorn algorithm)
3. **Batch Optimization**: Iterative process that refines the alignment using stochastic optimization
4. **Gromov-Wasserstein Distance**: Used for initialization in the multilingual case

```mermaid
flowchart LR
    subgraph "Alignment Pipeline"
        A["Input Embeddings"] --> B["Pre-processing\n(Normalization, Centering)"]
        B --> C["Initial Alignment"]
        C --> D["Iterative Refinement"]
        D --> E["Post-processing"]
        E --> F["Aligned Embeddings"]
    end
    
    subgraph "Optimization Methods"
        G["Sinkhorn Algorithm"] -.-> C
        H["Gradient Descent"] -.-> D
        I["Orthogonal Projection"] -.-> D
        J["Gromov-Wasserstein"] -.-> C
    end
```

Sources: [alignment/unsup_align.py:28-38](), [alignment/unsup_multialign.py:39-79](), [alignment/unsup_multialign.py:154-165]()

### Mathematical Functions Implemented

The code implements several key mathematical operations:

1. **Procrustes** function: Finds the orthogonal matrix that best maps one set of vectors to another
   ```python
   # Find the optimal orthogonal transformation
   def procrustes(X, Y):
       U, s, VT = np.linalg.svd(np.dot(X.T, Y))
       return np.dot(U, VT)
   ```

2. **Wasserstein Distance** computation: Implemented via the Python Optimal Transport (POT) library
   ```python
   # Compute optimal transport with Sinkhorn algorithm
   P = ot.sinkhorn(np.ones(n), np.ones(n), C, reg, stopThr=1e-3)
   ```

3. **RCSLS Loss**: A specialized loss function for refining cross-lingual word embeddings
   ```python
   # Retrieval-based loss for alignment refinement
   def rcsls(Xi, Xj, Zi, Zj, R, knn=10):
       # implementation details omitted
   ```

Sources: [alignment/unsup_align.py:28-38](), [alignment/unsup_multialign.py:39-79]()

## Optimization Process

The alignment tools use a two-stage optimization approach in the multilingual case:

1. **L2 Loss Optimization**:
   - Optimizes the squared distance between transformed embeddings
   - Uses optimal transport for computing soft alignments
   - Employs learning rate decay when progress stalls

2. **RCSLS Loss Optimization**:
   - Refines the alignment using a retrieval-based criterion (RCSLS)
   - Focuses on improving nearest neighbor accuracy
   - Crucial for downstream retrieval tasks like dictionary induction

This two-stage approach helps in finding a better alignment that works well for practical applications.

Sources: [alignment/unsup_multialign.py:92-119](), [alignment/unsup_multialign.py:122-152]()

## Usage and Workflow

### Data Flow and Processing

```mermaid
flowchart TB
    A["Pre-trained Source\nWord Embeddings\n(wiki.src_lang.vec)"] --> C["Alignment Process"]
    B["Pre-trained Target\nWord Embeddings\n(wiki.tgt_lang.vec)"] --> C
    D["Optional Bilingual Lexicon\n(For Supervised Method)"] -.-> C
    
    C --> E["Aligned Source Embeddings\n(output_src.vec)"]
    C --> F["Aligned Target Embeddings\n(output_tgt.vec)"]
    
    subgraph "Alignment Configuration"
        G["Vocabulary Size (--nmax)"]
        H["Learning Rate (--lr)"]
        I["Batch Size (--bsz)"]
        J["Number of Epochs (--nepoch)"]
        K["Regularization (--reg)"]
    end
    
    G -.-> C
    H -.-> C
    I -.-> C
    J -.-> C
    K -.-> C
```

Sources: [alignment/unsup_align.py:12-25](), [alignment/unsup_multialign.py:14-35]()

### Example Usage

To align word embeddings from two languages using the unsupervised method:

```bash
python alignment/unsup_align.py \
  --model_src data/wiki.en.vec \
  --model_tgt data/wiki.fr.vec \
  --lexicon data/dictionaries/en-fr.txt \
  --output_src output/wiki.en.aligned.vec \
  --output_tgt output/wiki.fr.aligned.vec \
  --nmax 20000 \
  --nepoch 5
```

For multilingual alignment of several languages:

```bash
python alignment/unsup_multialign.py \
  --embdir data/ \
  --outdir output/ \
  --lglist en-fr-es-it-pt-de \
  --maxload 20000 \
  --epoch 2 \
  --altepoch 100
```

Sources: [alignment/README.md:7-9](), [alignment/unsup_align.py:12-25](), [alignment/unsup_multialign.py:14-35]()

## Available Pre-aligned Embeddings

The fastText project provides pre-computed word alignments for numerous languages, which can be used directly without running the alignment process. These pre-aligned embeddings can be downloaded from the fastText website.

Key details:
- Available for Wikipedia embeddings in multiple languages
- Aligned to a common semantic space (using English as pivot)
- Ready to use for cross-lingual applications

Sources: [alignment/README.md:24-26]()

## References

The word alignment tools are based on research papers that describe the underlying methodologies:

1. For supervised alignment:
   - "Loss in Translation: Learning Bilingual Word Mapping with a Retrieval Criterion" by Joulin et al.

2. For unsupervised bilingual alignment:
   - "Unsupervised Alignment of Embeddings with Wasserstein Procrustes" by Grave et al.

3. For unsupervised multilingual alignment:
   - "Unsupervised Hyperalignment for Multilingual Word Embeddings" by Alaux et al.

These papers provide the theoretical foundation for the implementation in the fastText repository.

Sources: [alignment/README.md:30-67]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/faqs.md](docs/faqs.md)
- [download_model.py](download_model.py)
- [python/benchmarks/get_word_vector.py](python/benchmarks/get_word_vector.py)
- [python/fasttext_module/fasttext/util/__init__.py](python/fasttext_module/fasttext/util/__init__.py)
- [python/fasttext_module/fasttext/util/util.py](python/fasttext_module/fasttext/util/util.py)
- [reduce_model.py](reduce_model.py)
- [src/utils.cc](src/utils.cc)
- [src/utils.h](src/utils.h)

</details>



This page documents the various utility functions provided by the fastText library, which support core operations and extend the library's functionality. These utilities are organized into C++ utilities in the core library and Python utilities in the Python bindings, along with standalone utility scripts.

For information about word alignment tools, see [Word Alignment Tools](#7.1). For information about the core fastText API, see [FastText Class](#2.1).

## Overview of Utility Functions

The utilities in fastText can be categorized as follows:

```mermaid
graph TD
    A["fastText Utilities"] --> B["Core C++ Utilities"]
    A --> C["Python Utilities"]
    A --> D["Standalone Scripts"]
    
    B --> B1["File Operations"]
    B --> B2["Container Helpers"]
    B --> B3["Time/Duration Utilities"]
    B --> B4["Comparison Functions"]
    
    C --> C1["Model Evaluation"]
    C --> C2["Vector Operations"]
    C --> C3["Dimension Reduction"]
    C --> C4["Pre-trained Model Management"]
    
    D --> D1["reduce_model.py"]
    D --> D2["download_model.py"]
```

Sources: [src/utils.h](), [src/utils.cc](), [python/fasttext_module/fasttext/util/util.py](), [reduce_model.py](), [download_model.py]()

## Core C++ Utilities

The core C++ utilities are defined in the `fasttext::utils` namespace in [src/utils.h]() and [src/utils.cc](). These utilities provide fundamental operations used throughout the fastText codebase.

### File Operations

These utilities help with file handling operations, particularly important for loading and saving models:

```mermaid
graph LR
    A["File Operations"] --> B["size()"]
    A --> C["seek()"]
    
    B["size()"] -- "Gets file size" --> D["std::ifstream"]
    C["seek()"] -- "Repositions stream" --> D
```

- `size(std::ifstream& ifs)`: Returns the size of a file as an `int64_t`
- `seek(std::ifstream& ifs, int64_t pos)`: Repositions the file stream to a specific position

Sources: [src/utils.h:33-35](), [src/utils.cc:18-26]()

### Container Utilities

Template functions that provide common operations on containers:

- `contains<T>(const std::vector<T>& container, const T& value)`: Checks if a vector contains a value
- `containsSecond<T1, T2>(const std::vector<std::pair<T1, T2>>& container, const T2& value)`: Checks if a vector of pairs contains a specific second value

Sources: [src/utils.h:37-53]()

### Time and Duration Utilities

Utilities for measuring and formatting time durations:

- `getDuration(const std::chrono::steady_clock::time_point& start, const std::chrono::steady_clock::time_point& end)`: Calculates the duration between two time points in seconds
- `ClockPrint`: A class for formatting time durations in hours, minutes, and seconds format

```cpp
// Example usage of time utilities
auto start = std::chrono::steady_clock::now();
// ... perform operation ...
auto end = std::chrono::steady_clock::now();
double duration = utils::getDuration(start, end);
std::cout << "Time taken: " << utils::ClockPrint(duration) << std::endl;
```

Sources: [src/utils.h:55-66](), [src/utils.cc:28-45]()

### Comparison Utilities

Utility functions for comparisons:

- `compareFirstLess(const std::pair<double, double>& l, const double& r)`: Compares the first element of a pair with a double value

Sources: [src/utils.h:68](), [src/utils.cc:47-49]()

## Python Utilities

The Python interface provides additional utilities in the `fasttext.util` module to simplify common tasks.

### Model Evaluation Utilities

```mermaid
graph TD
    A["test()"] -- "evaluates" --> B["Model Predictions"]
    B -- "compared with" --> C["Ground Truth Labels"]
    A -- "returns" --> D["Precision and Recall"]
```

- `test(predictions, labels, k=1)`: Evaluates model predictions against ground truth labels, returning precision and recall metrics
  - Similar to the `test` method in the C++ implementation but can be used separately from model evaluation

Sources: [python/fasttext_module/fasttext/util/util.py:55-68]()

### Vector Operation Utilities

- `find_nearest_neighbor(query, vectors, ban_set, cossims=None)`: Finds the index of the closest vector to a query vector, excluding indices in the ban set
  - Useful for nearest neighbor search in word vector space

Sources: [python/fasttext_module/fasttext/util/util.py:71-91]()

### Model Dimension Reduction

The dimension reduction functionality allows reducing the size of word embedding models while preserving their semantic properties:

```mermaid
flowchart TD
    A["reduce_model()"] -- "accepts" --> B["fastText Model"]
    A -- "computes PCA on" --> C["Word Vectors"]
    A -- "returns" --> D["Reduced Dimension Model"]
    
    subgraph "Internal Process"
    E["_reduce_matrix()"] -- "applies PCA to" --> F["Input Matrix"]
    E -- "applies same transformation to" --> G["Output Matrix"]
    end
    
    A --> E
```

- `_reduce_matrix(X_orig, dim, eigv)`: Internal function that performs dimensionality reduction using PCA
- `reduce_model(ft_model, target_dim)`: Reduces the dimensionality of a fastText model by applying PCA to its matrices

Sources: [python/fasttext_module/fasttext/util/util.py:94-127]()

### Pre-trained Model Management

Utilities for downloading and managing pre-trained models:

```mermaid
flowchart TD
    A["download_model()"] -- "accepts" --> B["Language ID"]
    A -- "downloads from" --> C["fastText Website"]
    A -- "returns" --> D["Local Model Path"]
    
    subgraph "Internal Process"
    E["_download_file()"] -- "fetches" --> F["Compressed Model"]
    G["_download_gz_model()"] -- "uses" --> E
    H["_print_progress()"] -- "shows" --> I["Download Progress"]
    E -- "reports via" --> H
    end
    
    A -- "uses" --> G
```

- `_print_progress(downloaded_bytes, total_size)`: Internal function to display download progress
- `_download_file(url, write_file_name, chunk_size)`: Internal function to download a file from a URL
- `_download_gz_model(gz_file_name, if_exists)`: Internal function to download a gzipped model file
- `download_model(lang_id, if_exists='strict', dimension=None)`: Downloads a pre-trained language model for a specific language

Sources: [python/fasttext_module/fasttext/util/util.py:130-209]()

## Standalone Utility Scripts

fastText provides standalone Python scripts for common model management tasks.

### Model Reduction Script

The `reduce_model.py` script provides a command-line interface to reduce the dimensionality of a fastText model:

```mermaid
flowchart LR
    A["reduce_model.py"] -- "inputs" --> B["Original Model"]
    A -- "inputs" --> C["Target Dimension"]
    A -- "outputs" --> D["Reduced Model"]
    
    subgraph "Process"
    E["Load Model"] --> F["Reduce Dimensions via PCA"]
    F --> G["Save Reduced Model"]
    end
    
    A -- "performs" --> E
```

Usage:
```bash
python reduce_model.py model.bin 100 --overwrite
```

This command reduces `model.bin` to 100 dimensions and saves it as a new file with an appropriate name.

Sources: [reduce_model.py]()

### Model Download Script

The `download_model.py` script provides a command-line interface to download pre-trained language models:

```mermaid
flowchart LR
    A["download_model.py"] -- "inputs" --> B["Language ID"]
    A -- "downloads" --> C["Pre-trained Model"]
    
    subgraph "Process"
    D["Validate Language ID"] --> E["Download Compressed Model"]
    E --> F["Extract Model File"]
    end
    
    A -- "performs" --> D
```

Usage:
```bash
python download_model.py en --overwrite
```

This command downloads the pre-trained English language model.

Sources: [download_model.py]()

## Common Usage Patterns

### Reducing Model Size

fastText provides two main approaches to reduce model size:

1. **Dimension Reduction**: Reduces the number of dimensions in word vectors
   ```python
   import fasttext
   import fasttext.util
   
   # Load original model
   model = fasttext.load_model('cc.en.300.bin')
   
   # Reduce to 100 dimensions
   fasttext.util.reduce_model(model, 100)
   
   # Save reduced model
   model.save_model('cc.en.100.bin')
   ```

2. **Quantization**: Compresses the model by quantizing the parameters
   ```bash
   ./fasttext quantize -output model
   ```

Sources: [python/fasttext_module/fasttext/util/util.py:114-127](), [docs/faqs.md:10-15]()

### Working with Pre-trained Models

fastText provides utilities to download and manage pre-trained word vectors:

```python
import fasttext.util

# Download pre-trained model for English
model_path = fasttext.util.download_model('en', if_exists='strict')

# Load the model
model = fasttext.load_model(model_path)

# Reduce dimensions if needed
fasttext.util.reduce_model(model, 100)
```

Sources: [python/fasttext_module/fasttext/util/util.py:183-209](), [docs/faqs.md:66-67]()

## Performance Considerations

### Benchmarking Word Vector Retrieval

The benchmark script `get_word_vector.py` helps measure the performance of word vector retrieval:

```mermaid
flowchart TD
    A["get_word_vector.py"] -- "inputs" --> B["Model File"]
    A -- "inputs" --> C["Text Data"]
    A -- "measures" --> D["Time for Vector Retrieval"]
    
    subgraph "Process"
    E["Load Model"] --> F["Tokenize Text"]
    F --> G["Get Vectors for Tokens"]
    G --> H["Report Timing"]
    end
    
    A -- "executes" --> E
```

Usage:
```bash
python get_word_vector.py model.bin data.txt
```

Sources: [python/benchmarks/get_word_vector.py]()

## Summary

The utility functions in fastText provide support for:

1. **Core Operations**: File handling, container operations, time measurement, and comparisons
2. **Model Management**: Dimension reduction, quantization, and pre-trained model downloading
3. **Evaluation**: Testing model performance and finding nearest neighbors
4. **Performance Measurement**: Benchmarking operations like word vector retrieval

These utilities enhance the usability of fastText and enable efficient workflows for working with word embeddings and text classification models.

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [classification-example.sh](classification-example.sh)
- [quantization-example.sh](quantization-example.sh)
- [wikifil.pl](wikifil.pl)
- [word-vector-example.sh](word-vector-example.sh)

</details>



This page provides practical examples and tutorials for using the fastText library, demonstrating its core functionalities through working examples. The examples cover word vector training, text classification, and model quantization. For detailed information about specific components of fastText, see [Core Components](#2) and [Advanced Features](#5).

## Overview of Example Scripts

FastText includes several example scripts that demonstrate its key capabilities:

| Script | Purpose | Use Case |
|--------|---------|----------|
| word-vector-example.sh | Training word embeddings | Understanding semantic relationships between words |
| classification-example.sh | Text classification | Categorizing documents into predefined classes |
| quantization-example.sh | Model compression | Reducing model size while maintaining performance |

These scripts provide end-to-end workflows that include data preparation, model training, and evaluation.

## Word Vector Training Example

The word vector example demonstrates how to train word embeddings using the skipgram model on Wikipedia data.

### Word Vector Training Workflow

```mermaid
flowchart TD
    A["Download Data"]-->B["Preprocess Text"]
    B-->C["Train skipgram Model"]
    C-->D["Evaluate on Word Similarity"]
    
    subgraph "Data Preparation"
        A
        B
    end
    
    subgraph "Model Training"
        C
    end
    
    subgraph "Evaluation"
        D
    end
```

Sources: [word-vector-example.sh:1-40]()

The script performs the following steps:
1. Downloads the enwik9 dataset (Wikipedia data) and the Stanford Rare Word (RW) dataset for evaluation
2. Preprocesses the Wikipedia data using the `wikifil.pl` script
3. Trains a skipgram model with subword information
4. Evaluates the model on the word similarity task

Key parameters for training:
- Dimension: 100
- Learning rate: 0.025
- Window size: 5
- Negative samples: 5
- Character n-grams: min=3, max=6

For a more detailed tutorial on word vectors, see [Word Vector Examples](#8.1).

## Text Classification Example

The classification example shows how to build a text classifier using the DBpedia dataset.

### Text Classification Workflow

```mermaid
flowchart TD
    A["Download Dataset"]-->B["Normalize Text"]
    B-->C["Train Classifier"]
    C-->D["Test Model"]
    D-->E["Make Predictions"]
    
    subgraph "Data Preparation"
        A
        B
    end
    
    subgraph "Model Training"
        C
    end
    
    subgraph "Evaluation & Usage"
        D
        E
    end
```

Sources: [classification-example.sh:1-42]()

The script demonstrates:
1. Downloading the DBpedia dataset
2. Preprocessing text with the `normalize_text` function
3. Training a supervised model for text classification
4. Evaluating model accuracy
5. Making predictions on test data

Key parameters used:
- Dimension: 10
- Learning rate: 0.1
- Word n-grams: 2
- Training epochs: 5

For a more comprehensive guide on text classification, see [Text Classification Examples](#8.2).

## Model Quantization Example

The quantization example demonstrates how to compress a trained model while maintaining performance.

### Quantization Workflow

```mermaid
flowchart TD
    A["Train Full Model"]-->B["Quantize Model"]
    B-->C["Test Original Model"]
    B-->D["Test Quantized Model"]
    C-->E["Compare Size & Performance"]
    D-->E
    
    subgraph "Original Model"
        A
        C
    end
    
    subgraph "Quantized Model"
        B
        D
    end
    
    subgraph "Analysis"
        E
    end
```

Sources: [quantization-example.sh:1-41]()

The quantization process:
1. Trains a standard supervised model (same as in the classification example)
2. Applies quantization to reduce model size
3. Tests both the original and quantized models
4. Compares model sizes and performance metrics

Key quantization parameters:
- qnorm: Quantize the normalization factors
- retrain: Fine-tune the model after quantization
- cutoff: Limit on the number of words in the dictionary

The example typically shows a significant reduction in model size (often 4-10x smaller) with minimal loss in accuracy.

## Text Preprocessing

All examples include text preprocessing steps essential for optimal fastText performance.

### Wikipedia Preprocessing

The `wikifil.pl` script cleans Wikipedia XML dumps by:
- Converting text to lowercase
- Removing XML tags, references, tables, and special characters
- Spelling out digits (e.g., "9" becomes "nine")
- Preserving only lowercase letters and spaces

Sources: [wikifil.pl:1-58]()

### Classification Text Normalization

The `normalize_text` function in the classification examples:
- Converts text to lowercase
- Adds label prefixes (`__label__`)
- Handles punctuation by adding spaces around it
- Removes extra spaces
- Randomizes the order of examples

Sources: [classification-example.sh:10-19](), [quantization-example.sh:1-10]()

## FastText Command Reference

The example scripts use different fastText commands for different tasks:

```mermaid
flowchart TD
    A["fasttext"]-->B["skipgram"]
    A-->C["supervised"]
    A-->D["print-word-vectors"]
    A-->E["test"]
    A-->F["predict"]
    A-->G["quantize"]
    
    B-->H["word-vector-example.sh"]
    C-->I["classification-example.sh"]
    D-->H
    E-->I
    E-->J["quantization-example.sh"]
    F-->I
    G-->J
```

Common fastText commands demonstrated in the examples:
- `skipgram`: Train word vectors using the skipgram model
- `supervised`: Train a text classifier
- `print-word-vectors`: Output vectors for words
- `test`: Evaluate a model's performance
- `predict`: Make predictions on new data
- `quantize`: Compress a trained model

Sources: [word-vector-example.sh:31-37](), [classification-example.sh:37-41](), [quantization-example.sh:28-37]()

## Comparison of Example Parameters

The examples showcase different parameter configurations depending on the task:

| Parameter | Word Vectors | Text Classification | Purpose |
|-----------|--------------|---------------------|---------|
| dim | 100 | 10 | Embedding dimension |
| lr | 0.025 | 0.1 | Learning rate |
| wordNgrams | N/A | 2 | Word n-gram features |
| minCount | 5 | 1 | Minimum word count |
| epoch | 1 | 5 | Training epochs |
| loss | ns (negative sampling) | softmax (default) | Loss function |
| minn/maxn | 3/6 | N/A | Character n-gram range |

These parameters can be customized for specific use cases and datasets. For more advanced configuration options, see [Command Line Interface](#2.4).

## Example Data Flow

The following diagram shows how data flows through the fastText system in the example scripts:

```mermaid
flowchart LR
    A["Raw Data"]-->B["Preprocessed Text"]
    B-->C["Dictionary"]
    B-->D["Training"]
    C-->D
    D-->E["Model (.bin)"]
    E-->F["Evaluation"]
    E-->G["Prediction"]
    E-->H["Quantization"]
    H-->I["Compressed Model (.ftz)"]
    I-->F
    I-->G
```

This data flow is consistent across all examples, with variations in the specific preprocessing steps and model types.

Sources: [word-vector-example.sh:16-33](), [classification-example.sh:27-41](), [quantization-example.sh:18-37]()

## Next Steps

After working through these examples, you can:

1. Experiment with different parameters to optimize for your specific task
2. Apply the models to your own datasets
3. Use the trained models in applications via the FastText APIs
4. Explore advanced features like automatic hyperparameter tuning

For more information on integrating FastText into your applications, see [Python Interface](#6.1) and [WebAssembly Interface](#6.2).

---

# Page: Word Vector Examples

# Word Vector Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [classification-example.sh](classification-example.sh)
- [quantization-example.sh](quantization-example.sh)
- [wikifil.pl](wikifil.pl)
- [word-vector-example.sh](word-vector-example.sh)

</details>



This document provides a step-by-step tutorial for training and using word vectors with fastText. It focuses on practical examples using the skipgram algorithm to generate high-quality word embeddings. For text classification examples, see [Text Classification Examples](#8.2).

## Introduction to Word Vectors

Word vectors (or word embeddings) are dense vector representations of words in a continuous vector space. In fastText, these representations capture semantic and syntactic similarities between words, even accounting for subword information. This tutorial demonstrates how to train, use, and evaluate word vectors using the fastText library.

Sources: [word-vector-example.sh:1-40]()

## Overall Workflow

The following diagram illustrates the complete workflow for training and evaluating word vectors with fastText:

```mermaid
flowchart LR
    subgraph "Data Preparation"
        A["Download Data"] --> B["Data Preprocessing"]
        B --> C["Training Corpus"]
    end
    
    subgraph "Model Training"
        C --> D["FastText skipgram"]
        D --> E["Word Vector Model (.bin)"]
    end
    
    subgraph "Evaluation & Usage"
        E --> F["Extract Word Vectors"]
        E --> G["Similar Word Queries"]
        E --> H["Analogies"]
        F --> I["Evaluate on Test Set"]
    end
    
    style "Data Preparation" fill:#f5f5f5,stroke:#333
    style "Model Training" fill:#f5f5f5,stroke:#333
    style "Evaluation & Usage" fill:#f5f5f5,stroke:#333
```

Sources: [word-vector-example.sh:10-39]()

## Data Preparation

Training quality word vectors requires a large corpus of text. The example script uses Wikipedia text from the enwik9 dataset:

1. Download the enwik9 dataset (first 10^9 bytes of Wikipedia)
2. Extract and preprocess the data using the wikifil.pl script
3. Prepare the evaluation dataset (Stanford Rare Word dataset)

```mermaid
flowchart TD
    A["enwik9.zip"] --> |"unzip"| B["enwik9 (raw Wikipedia XML)"]
    B --> |"wikifil.pl"| C["fil9 (clean text)"]
    D["rw.zip"] --> |"unzip"| E["rw.txt (evaluation data)"]
    
    subgraph "fastText Training"
        C --> F["skipgram model"]
    end
```

The `wikifil.pl` script performs crucial text cleaning operations:
- Extracts main content from Wikipedia XML
- Removes markup, tables, and other non-textual elements
- Converts uppercase to lowercase
- Normalizes spacing

Sources: [word-vector-example.sh:10-27](), [wikifil.pl:1-58]()

## Training Word Vectors

FastText provides two algorithms for training word vectors:
1. **Skipgram**: Predicts context words given a target word
2. **CBOW (Continuous Bag of Words)**: Predicts a target word given its context

The example script uses the skipgram model, which typically produces higher quality vectors for rare words.

### Model Parameters

The skipgram model training command with its parameters:

```
./fasttext skipgram -input "${DATADIR}"/fil9 -output "${RESULTDIR}"/fil9 -lr 0.025 -dim 100 \
  -ws 5 -epoch 1 -minCount 5 -neg 5 -loss ns -bucket 2000000 \
  -minn 3 -maxn 6 -thread 4 -t 1e-4 -lrUpdateRate 100
```

Key parameters explained:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| input | Training file path | fil9 |
| output | Output model prefix | fil9 |
| lr | Learning rate | 0.025 |
| dim | Word vector dimension | 100 |
| ws | Context window size | 5 |
| epoch | Number of training epochs | 1 |
| minCount | Minimum word count | 5 |
| neg | Number of negatives in negative sampling | 5 |
| loss | Loss function (ns: negative sampling) | ns |
| bucket | Number of buckets for hashing | 2000000 |
| minn | Min length of char n-gram | 3 |
| maxn | Max length of char n-gram | 6 |
| thread | Number of threads | 4 |
| t | Sampling threshold | 1e-4 |
| lrUpdateRate | Rate of updates for learning rate | 100 |

Sources: [word-vector-example.sh:29-33]()

### Skipgram Model Architecture

The following diagram shows how the skipgram model in fastText works:

```mermaid
flowchart TD
    A["Input Word"] --> B["Word to Vector Lookup"]
    B --> C["Project to Hidden Layer"]
    C --> D["Output Projection"]
    D --> E["Negative Sampling Loss"]
    E --> F["Update Word Vectors"]
    
    subgraph "Subword Features"
        G["Character n-grams"]
        H["Subword Vectors"]
        A --> G
        G --> H
        H --> C
    end
```

Unlike traditional word2vec, fastText uses subword information (character n-grams) to enrich word representations, which helps capture morphological patterns and handle out-of-vocabulary words.

Sources: [word-vector-example.sh:31-33]()

## Using Trained Word Vectors

After training, the model is saved as both a binary file (`.bin`) and a text file (`.vec`):
- The `.bin` file contains the complete model that can be loaded by fastText
- The `.vec` file contains word vectors in a simple text format

### Extracting Word Vectors

To extract vectors for specific words:

```
cat "${DATADIR}"/queries.txt | ./fasttext print-word-vectors "${RESULTDIR}"/fil9.bin > "${RESULTDIR}"/vectors.txt
```

This command takes a list of words and outputs their vector representations.

Sources: [word-vector-example.sh:35-37]()

### Common Operations with Word Vectors

Once you have a trained model, you can perform various operations:

```mermaid
flowchart LR
    A["fastText Model (.bin)"] --> B["print-word-vectors"]
    A --> C["nearest-neighbors"]
    A --> D["analogies"]
    
    B --> E["Word Vector Representation"]
    C --> F["Similar Words List"]
    D --> G["Analogy Results"]
    
    subgraph "Example Operations"
        H["word2vec('king') - word2vec('man') + word2vec('woman') = ?"]
        I["Find words closest to 'computer'"]
    end
    
    D --> H
    C --> I
```

Sources: [word-vector-example.sh:37]()

## Evaluating Word Vectors

The example script evaluates word vectors using the Stanford Rare Word (RW) dataset, which measures the correlation between human similarity judgments and cosine similarities of word vectors.

The evaluation process:
1. Extract word vectors for words in the evaluation dataset
2. Compute cosine similarities between word pairs
3. Calculate correlation with human judgments

```
python eval.py -m "${RESULTDIR}"/vectors.txt -d "${DATADIR}"/rw/rw.txt
```

Higher correlation indicates better quality word vectors.

Sources: [word-vector-example.sh:23-27](), [word-vector-example.sh:39]()

## Performance Considerations

Training quality word vectors requires balancing several factors:

| Factor | Impact | Recommendation |
|--------|--------|---------------|
| Training corpus size | Larger corpus → better vectors | Use at least 100MB of text |
| Vector dimension | Higher dimension → better quality but slower training | 100-300 dimensions is typical |
| Context window | Larger window captures more topical similarity | 5-10 is common |
| Subword settings | Enables handling OOV words | minn=3, maxn=6 works well for English |
| Negative samples | More samples → slower but better quality | 5-20 is typical |
| Training epochs | More epochs → better vectors | 5-50 for small datasets, 1-5 for large ones |

Sources: [word-vector-example.sh:31-33]()

## Code Implementation Details

Under the hood, fastText implements the skipgram model using several key components:

```mermaid
classDiagram
    class "FastText" {
        +Dictionary dict
        +Model model
        +Args args
        +train()
        +getWordVector()
        +loadModel()
        +saveModel()
    }
    
    class "Model" {
        +Matrix wi_
        +Matrix wo_
        +computeHidden()
        +update()
        +computeOutputSoftmax()
    }
    
    class "Dictionary" {
        +std::vector~entry~ words_
        +initTableDiscard()
        +getLine()
        +computeSubwords()
    }
    
    class "Args" {
        +std::string input
        +std::string output
        +double lr
        +int dim
        +int ws
        +model_name model
        +loss_name loss
    }
    
    FastText --> Dictionary
    FastText --> Model
    FastText --> Args
```

When training word vectors:
1. The `Dictionary` component processes input text and handles vocabulary
2. The `Model` component manages the neural network architecture
3. The skipgram implementation updates vectors based on the context prediction task

Sources: [word-vector-example.sh:31-33]()

## Example Use Cases

Word vectors can be used for a variety of NLP tasks:

1. **Finding similar words**: Use cosine similarity to find semantically related terms
2. **Word analogies**: king - man + woman = queen
3. **Document classification**: Average word vectors to represent documents
4. **Named entity recognition**: Word vectors as features for sequence labeling
5. **Machine translation**: Initial representations for translation systems
6. **Sentiment analysis**: Detecting the emotional tone of text

By leveraging the subword information captured by fastText, these vectors work particularly well for morphologically rich languages and handling out-of-vocabulary words.

Sources: [word-vector-example.sh:1-40]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [runtests.py](runtests.py)
- [src/densematrix.cc](src/densematrix.cc)
- [tests/fetch_test_data.sh](tests/fetch_test_data.sh)

</details>



This document provides a comprehensive guide to the build system and testing infrastructure for the fastText library. It covers how to build the library from source code, configure different build options, and run the test suite to ensure everything works as expected. For information about the code structure and architecture, see [Core Components](#2).

## 1. Build System

fastText offers both a traditional Makefile build system and CMake support, providing flexibility for different development environments.

### 1.1 Makefile Build System

The Makefile defines several build targets for different purposes:

| Target | Description | Compilation Flags |
|--------|-------------|------------------|
| `opt` | Optimized build for production use | `-O3 -funroll-loops -DNDEBUG` |
| `debug` | Debug build with symbols | `-g -O0 -fno-inline` |
| `coverage` | Build with coverage instrumentation | `-O0 -fno-inline -fprofile-arcs --coverage` |
| `wasm` | WebAssembly build for browser use | Various WASM-specific flags |

```mermaid
graph TD
    A["make target"] --> B{Target Type}
    B -->|"make opt"| C["Optimized Build"]
    B -->|"make debug"| D["Debug Build"]
    B -->|"make coverage"| E["Coverage Build"]
    B -->|"make wasm"| F["WebAssembly Build"]
    C --> G["fasttext binary"]
    D --> G
    E --> G
    F --> H["webassembly/fasttext_wasm.js"]
```

The Makefile compiles each source file separately and then links them to create the final binary. Dependencies are tracked to ensure proper rebuilds when files change.

Sources: [Makefile:9-124]()

### 1.2 CMake Build System

CMake provides a more modern build system with better platform compatibility:

```mermaid
flowchart TD
    A["CMake Configuration"] --> B["cmake_minimum_required: 2.8.9"]
    A --> C["C++17 Standard"]
    A --> D["Compiler Flags"]
    A --> E["Target Libraries"]
    E --> F["fasttext-shared"]
    E --> G["fasttext-static"]
    E --> H["fasttext-static_pic"]
    E --> I["fasttext-bin"]
    A --> J["Installation Rules"]
```

The CMake configuration defines multiple targets:
- `fasttext-shared` - Shared library (.so/.dll)
- `fasttext-static` - Static library (.a/.lib)
- `fasttext-static_pic` - Position-independent static library
- `fasttext-bin` - Executable binary

Sources: [CMakeLists.txt:9-80]()

## 2. Building from Source

### 2.1 Building with Make

To build fastText using the Makefile:

1. Optimized build (recommended for production):
   ```bash
   make
   # or explicitly
   make opt
   ```

2. Debug build (for development):
   ```bash
   make debug
   ```

3. Build with code coverage:
   ```bash
   make coverage
   ```

4. Build WebAssembly version:
   ```bash
   make wasm
   ```

5. Clean build artifacts:
   ```bash
   make clean
   ```

Sources: [Makefile:14-72]()

### 2.2 Building with CMake

To build fastText using CMake:

1. Create and enter a build directory:
   ```bash
   mkdir build
   cd build
   ```

2. Configure with CMake:
   ```bash
   cmake ..
   ```

3. Build:
   ```bash
   make
   ```

4. Install (optional):
   ```bash
   make install
   ```

CMake supports various options for configuration. For example, to create a debug build:

```bash
cmake -DCMAKE_BUILD_TYPE=Debug ..
```

Sources: [CMakeLists.txt:9-80]()

## 3. Source Code Organization

The fastText source code is organized as follows:

```mermaid
graph TD
    A["fastText Repository"] --> B["src/"]
    A --> C["webassembly/"]
    A --> D["tests/"]
    A --> E["python/"]
    B --> F["Core Components"]
    F --> F1["fasttext.h/cc"]
    F --> F2["model.h/cc"]
    F --> F3["dictionary.h/cc"]
    F --> F4["args.h/cc"]
    B --> G["Matrix Operations"]
    G --> G1["matrix.h/cc"]
    G --> G2["densematrix.h/cc"]
    G --> G3["quantmatrix.h/cc"]
    G --> G4["vector.h/cc"]
    B --> H["Learning Components"]
    H --> H1["loss.h/cc"]
    H --> H2["productquantizer.h/cc"]
    H --> H3["meter.h/cc"]
    C --> I["WebAssembly Interface"]
    D --> J["Testing Code"]
    E --> K["Python Bindings"]
```

Sources: [Makefile:11-65](), [CMakeLists.txt:22-52]()

## 4. Testing Infrastructure

fastText includes a comprehensive testing framework to verify correctness of the implementation through both unit tests and integration tests.

### 4.1 Test Runner

Tests are executed using the `runtests.py` Python script, which supports both unit tests and integration tests:

```mermaid
flowchart TD
    A["runtests.py"] --> B{"Test Type"}
    B -->|"--unit-tests"| C["Unit Tests"]
    B -->|"--integration-tests"| D["Integration Tests"]
    D --> E["Requires Test Data"]
    E --> F["fetch_test_data.sh"]
    C --> G["Test Results"]
    D --> G
```

The test runner provides the following options:
- `--unit-tests` - Run unit tests only
- `--integration-tests` - Run integration tests (requires test data)
- `--verbose` - Control verbosity level
- `--data-dir` - Specify test data directory

Sources: [runtests.py:1-61]()

### 4.2 Test Data Preparation

Integration tests require test datasets, which can be obtained using the `fetch_test_data.sh` script:

```mermaid
flowchart TD
    A["fetch_test_data.sh"] --> B["Download Resources"]
    B --> C["Unsupervised Datasets"]
    B --> D["Supervised Datasets"]
    C --> C1["enwik9"]
    C --> C2["rw dataset"]
    D --> D1["dbpedia"]
    D --> D2["cooking"]
    D --> D3["langid"]
    D --> D4["ag_news"]
    D --> D5["Other classification datasets"]
    B --> E["Preprocessing"]
    E --> F["Text Normalization"]
    E --> G["Train/Test Splitting"]
```

The script downloads various datasets used for testing fastText's performance on both unsupervised tasks (word vectors) and supervised tasks (text classification).

Sources: [tests/fetch_test_data.sh:1-204]()

### 4.3 Running Tests

To run the test suite:

1. First, fetch the required test data:
   ```bash
   cd tests
   ./fetch_test_data.sh
   ```

2. Run unit tests:
   ```bash
   python runtests.py --unit-tests
   ```

3. Run integration tests (requires test data):
   ```bash
   python runtests.py --integration-tests --data-dir /path/to/test/data
   ```

4. Run both unit and integration tests:
   ```bash
   python runtests.py --unit-tests --integration-tests --data-dir /path/to/test/data
   ```

Sources: [runtests.py:26-60]()

## 5. Debugging and Profiling

### 5.1 Debug Build

The debug build configuration includes debug symbols and disables optimizations to facilitate debugging:

```bash
make debug
```

This creates a binary with debug information that can be used with GDB or other debuggers:

```bash
gdb ./fasttext
```

Sources: [Makefile:20-21]()

### 5.2 Coverage Analysis

For code coverage analysis, use the coverage build target:

```bash
make coverage
```

After running tests, you can generate coverage reports using tools like gcov/lcov:

```bash
lcov --capture --directory . --output-file coverage.info
genhtml coverage.info --output-directory coverage_report
```

Sources: [Makefile:17-18]()

## 6. WebAssembly Support

fastText can be compiled to WebAssembly for use in web browsers:

```mermaid
flowchart TD
    A["make wasm"] --> B["Emscripten Compiler"]
    B --> C["fasttext_wasm.js"]
    B --> D["fasttext_wasm.wasm"]
    C --> E["JavaScript API"]
    D --> F["WebAssembly Binary"]
    E --> G["Web Browser Usage"]
    F --> G
```

The WebAssembly build uses Emscripten to compile the C++ code to WebAssembly with JavaScript bindings. The build process creates:

1. `webassembly/fasttext_wasm.js` - JavaScript interface
2. `webassembly/fasttext_wasm.wasm` - WebAssembly binary

The build configuration includes special flags for browser compatibility and file system emulation.

Sources: [Makefile:23-26](), [Makefile:75-123]()

## 7. Continuous Integration

While not explicitly described in the provided files, the repository structure suggests support for continuous integration workflows:

1. The presence of a test runner script (`runtests.py`)
2. Support for code coverage builds
3. Automated test data fetching (`fetch_test_data.sh`)

These components enable automated testing in CI environments to ensure code quality and prevent regressions when changes are made to the codebase.

## 8. Common Development Tasks

| Task | Command |
|------|---------|
| Build optimized binary | `make opt` |
| Build debug version | `make debug` |
| Run unit tests | `python runtests.py --unit-tests` |
| Run integration tests | `python runtests.py --integration-tests --data-dir /path/to/data` |
| Clean build artifacts | `make clean` |
| Build WebAssembly version | `make wasm` |
| Generate coverage report | `make coverage` followed by coverage tool commands |

Sources: [Makefile:14-72](), [runtests.py:26-60]()

## 9. Advanced Compilation Options

The compilation process supports various processor-specific optimizations through the detection of SIMD instruction sets:

```mermaid
flowchart TD
    A["Matrix Operations"] --> B{"CPU Feature Detection"}
    B -->|"__AVX512F__ defined"| C["AVX-512 Optimizations"]
    B -->|"__AVX__ defined"| D["AVX Optimizations"]
    B -->|"__SSE__ defined"| E["SSE Optimizations"]
    B -->|"None detected"| F["Generic Implementation"]
    C --> G["Fastest Performance"]
    D --> H["Fast Performance"]
    E --> I["Improved Performance"]
    F --> J["Baseline Performance"]
```

The code uses preprocessor directives to select the appropriate SIMD implementation based on the target CPU capabilities, which can significantly improve performance for numerical operations.

Sources: [src/densematrix.cc:18-169]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [src/densematrix.cc](src/densematrix.cc)

</details>



This document describes the build system used for compiling and installing the fastText library from source code. It covers both the Make-based and CMake-based build approaches, their configuration options, and the build artifacts produced. For information about running tests on the fastText codebase, see [Testing Framework](#9.2).

## Overview

The fastText library uses a dual build system approach, supporting both traditional Makefiles and modern CMake workflows. This flexibility allows developers to integrate fastText into various project structures and environments. The build system supports multiple compilation targets including:

- Standard C++ compilation for CPU systems
- Optimized builds with architecture-specific instructions
- Debug builds with debugging symbols
- WebAssembly compilation for browser-based deployments
- Code coverage instrumentation

### Build System Architecture

```mermaid
flowchart TD
    subgraph "Build Systems"
        Make["Make Build System"]
        CMake["CMake Build System"]
    end

    subgraph "Source Files"
        SrcFiles["C++ Source Files (.cc)"]
        Headers["Header Files (.h)"]
    end

    subgraph "Build Targets"
        Default["Default (opt)"]
        Debug["Debug"]
        Coverage["Coverage"]
        Wasm["WebAssembly"]
    end

    subgraph "Build Artifacts"
        Executable["fasttext Executable"]
        SharedLib["libfasttext.so"]
        StaticLib["libfasttext.a"]
        StaticPICLib["libfasttext_pic.a"]
        WasmModule["fasttext_wasm.js/wasm"]
    end

    SrcFiles --> Make
    Headers --> Make
    SrcFiles --> CMake
    Headers --> CMake
    
    Make --> Default
    Make --> Debug
    Make --> Coverage
    Make --> Wasm
    
    CMake --> SharedLib
    CMake --> StaticLib
    CMake --> StaticPICLib
    CMake --> Executable
    
    Default --> Executable
    Debug --> Executable
    Coverage --> Executable
    Wasm --> WasmModule
```

Sources: [Makefile:1-125](), [CMakeLists.txt:1-81]()

## Make-based Build

The Make-based build system is defined in the project's Makefile and represents the primary build approach. It defines several build targets and handles the compilation of individual source files.

### Build Targets

The Makefile provides the following main build targets:

| Target | Description | Command |
|--------|-------------|---------|
| `opt` (default) | Optimized build with `-O3` optimizations | `make` or `make opt` |
| `debug` | Debug build with debugging symbols | `make debug` |
| `coverage` | Build with code coverage instrumentation | `make coverage` |
| `wasm` | WebAssembly build for browsers | `make wasm` |
| `clean` | Remove build artifacts | `make clean` |

Sources: [Makefile:14-26](), [Makefile:71-72]()

### Compilation Process

```mermaid
flowchart LR
    SrcFiles["Source Files (.cc)"] --> CompileStep["Compilation (CXX)"]
    CompileStep --> ObjectFiles["Object Files (.o)"]
    ObjectFiles --> LinkStep["Linking (CXX)"]
    LinkStep --> Executable["fasttext Binary"]

    subgraph "fasttext Object Files"
        direction TB
        args["args.o"]
        autotune["autotune.o"]
        matrix["matrix.o"]
        dictionary["dictionary.o"]
        loss["loss.o"]
        productquantizer["productquantizer.o"]
        densematrix["densematrix.o"]
        quantmatrix["quantmatrix.o"]
        vector["vector.o"]
        model["model.o"]
        utils["utils.o"]
        meter["meter.o"]
        fasttext["fasttext.o"]
    end
```

Sources: [Makefile:11](), [Makefile:29-66](), [Makefile:68-69]()

### WebAssembly Build

The WebAssembly build uses Emscripten to compile the C++ codebase into WebAssembly modules that can run in web browsers. This builds the fastText functionality as a JavaScript module with a WebAssembly binary.

```mermaid
flowchart LR
    SrcFiles["Source Files (.cc)"] --> BC["LLVM Bitcode (.bc)"]
    BC --> EmCC["Emscripten Compiler (em++)"]
    EmCC --> WasmJS["fasttext_wasm.js"]
    EmCC --> WasmBin["fasttext_wasm.wasm"]
```

Sources: [Makefile:75-123]()

### Build Configuration

The Makefile defines several key configuration variables that control the build process:

| Variable | Description | Default Value |
|----------|-------------|---------------|
| `CXX` | C++ compiler | `c++` |
| `CXXFLAGS` | Compiler flags | `-pthread -std=c++17 -march=native` |
| `OBJS` | Object files to include | All source files compiled to .o |
| `INCLUDES` | Include directories | `-I.` |
| `EMCXX` | Emscripten C++ compiler | `em++` |
| `EMCXXFLAGS` | Emscripten compiler flags | WebAssembly settings |

Sources: [Makefile:9-12](), [Makefile:75-77]()

## CMake-based Build

The CMake build system provides an alternative approach, primarily focused on library builds and installation. It generates both shared and static libraries along with the main executable.

### Libraries and Artifacts

The CMake build produces the following artifacts:

| Artifact | Description | Install Location |
|----------|-------------|------------------|
| `libfasttext.so` | Shared library | `lib/` |
| `libfasttext.a` | Static library | `lib/` |
| `libfasttext_pic.a` | Position-independent static library | `lib/` |
| `fasttext` | Main executable | `bin/` |
| Header files | Public header files | `include/fasttext/` |

Sources: [CMakeLists.txt:61-80]()

### CMake Configuration

```mermaid
flowchart TD
    CMake["CMakeLists.txt"] --> Config["Configure"]
    Config --> Generate["Generate Build Files"]
    Generate --> Build["Build"]
    Build --> Install["Install"]
    
    subgraph "Configuration Options"
        CXXStandard["CMAKE_CXX_STANDARD=17"]
        Flags["CMAKE_CXX_FLAGS"]
        Version["fasttext_VERSION"]
    end
    
    subgraph "Build Targets"
        SharedLibrary["fasttext-shared"]
        StaticLibrary["fasttext-static"]
        StaticPICLibrary["fasttext-static_pic"]
        Binary["fasttext-bin"]
    end
```

Sources: [CMakeLists.txt:9-21](), [CMakeLists.txt:61-80]()

### Using CMake to Build

To build fastText using CMake:

```bash
mkdir build
cd build
cmake ..
make
make install  # Optional, may require sudo
```

The CMake build system will automatically detect the platform and configure the build accordingly. It also generates a pkg-config file (`fasttext.pc`) to make it easier to integrate fastText into other projects.

Sources: [CMakeLists.txt:55-59]()

## Build Artifacts and Organization

### Core Components

The build process compiles the following core components:

```mermaid
classDiagram
    class FastText {
        +train()
        +loadModel()
        +predict()
        +getWordVector()
    }
    
    class Model {
        -input_: Matrix
        -output_: Matrix
        +predict()
        +computeHidden()
    }
    
    class Dictionary {
        -words_: vector
        -subwords_: vector
        +getLine()
        +getSubwords()
    }
    
    class Matrix {
        +m_: int64_t
        +n_: int64_t
        +dotRow()
        +l2NormRow()
    }
    
    FastText --> Model
    FastText --> Dictionary
    Model --> Matrix
```

Sources: [CMakeLists.txt:22-36](), [Makefile:11]()

### Directory Structure

The build system operates on the following directory structure:

| Directory | Description |
|-----------|-------------|
| `src/` | Source code files (.cc and .h) |
| `webassembly/` | WebAssembly-specific source files |
| `build/` | Generated by CMake, contains build artifacts |

Sources: [CMakeLists.txt:38-52](), [Makefile:29-120]()

## Build System Dependencies

To successfully build fastText, the following dependencies are required:

1. A C++17 compatible compiler (GCC 7+ or Clang 5+)
2. GNU Make (for Makefile builds)
3. CMake 2.8.9+ (for CMake builds)
4. Emscripten SDK (only for WebAssembly builds)

The core fastText library has no external runtime dependencies, making it easy to deploy in various environments.

Sources: [Makefile:9-10](), [CMakeLists.txt:9-12]()

## Platform-Specific Optimizations

The build system includes platform-specific optimizations through CPU feature detection. It checks for the presence of SIMD instruction sets like AVX512F, AVX, and SSE, which are used to accelerate matrix operations.

```mermaid
flowchart TD
    Compile["Compile Time"] --> DetectCPU["CPU Feature Detection"]
    DetectCPU --> HasAVX512{"Has AVX512F?"}
    HasAVX512 -->|Yes| UseAVX512["Use AVX512F Instructions"]
    HasAVX512 -->|No| HasAVX{"Has AVX?"}
    HasAVX -->|Yes| UseAVX["Use AVX Instructions"]
    HasAVX -->|No| HasSSE{"Has SSE?"}
    HasSSE -->|Yes| UseSSE["Use SSE Instructions"]
    HasSSE -->|No| UseRegular["Use Regular Instructions"]
```

Sources: [src/densematrix.cc:18-169]()

## Conclusion

The fastText build system provides flexible and efficient methods for compiling the library for various platforms and use cases. By supporting both Make and CMake, it accommodates different developer workflows and integration scenarios. The optimization options allow users to tailor the build to their specific performance needs, while the WebAssembly support enables deployment in browser environments.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtests.py](runtests.py)
- [tests/fetch_test_data.sh](tests/fetch_test_data.sh)

</details>



This document details the testing infrastructure for the fastText library, explaining how tests are organized, run, and extended. For information about building fastText from source, see [Build System](#9.1).

## 1. Overview

The fastText testing framework consists of two main components:

1. **Unit Tests**: Verify individual components of the library
2. **Integration Tests**: End-to-end testing using real-world datasets

The testing framework is designed to ensure correctness of both unsupervised learning (word embeddings) and supervised learning (text classification) functionality.

## 2. Testing Architecture

### Test System Organization

```mermaid
flowchart TD
    subgraph "Test Runner"
        Runner["runtests.py"]
    end
    
    subgraph "Test Generators"
        UnitGen["gen_unit_tests()"]
        IntegGen["gen_tests()"]
    end
    
    subgraph "Test Data"
        FetchData["fetch_test_data.sh"]
        DataDir["Data Directory"]
    end
    
    Runner --> UnitGen
    Runner --> IntegGen
    IntegGen --> DataDir
    FetchData --> DataDir
```

Sources: [runtests.py:11-28]()

### Test Execution Flow

```mermaid
flowchart TD
    Start["Start Testing"] --> RunTests["runtests.py"]
    
    RunTests --> UnitTestsDecision{"Run Unit Tests?"}
    UnitTestsDecision -->|"Yes (-u flag)"| RunUnitTests["Run Unit Tests\n(gen_unit_tests)"]
    UnitTestsDecision -->|No| IntegTestsDecision
    
    RunUnitTests --> IntegTestsDecision{"Run Integration Tests?"}
    
    IntegTestsDecision -->|"Yes (-i flag)"| DataDirCheck{"Data Directory Specified?"}
    IntegTestsDecision -->|No| End["End Testing"]
    
    DataDirCheck -->|"Yes (--data-dir flag)"| RunIntegTests["Run Integration Tests\n(gen_tests)"]
    DataDirCheck -->|No| Error["Error: Data Directory Required"]
    
    RunIntegTests --> End
    Error --> End
```

Sources: [runtests.py:30-60]()

## 3. Unit Tests

Unit tests verify individual components of the fastText library without requiring external data. They are generated by the `gen_unit_tests()` function from the `fasttext.tests` module.

### Components Tested

Unit tests cover:

- `Dictionary` class operations
- Vector operations
- Model initialization
- Arguments parsing
- Matrix operations (dense and quantized)
- Utility functions

These tests run quickly and provide rapid feedback during development.

Sources: [runtests.py:22-23](), [runtests.py:52]()

## 4. Integration Tests

Integration tests verify that the entire fastText system works correctly with real-world data. Generated by the `gen_tests()` function, they require test data that must be downloaded separately.

### Integration Test Workflow

```mermaid
flowchart LR
    Data["Test Data"] --> Train["Model Training"]
    Train --> Evaluate["Model Evaluation"]
    Evaluate --> Verify["Results Verification"]
    
    subgraph "Test Categories"
        WordEmbed["CBOW & Skipgram Tests"]
        TextClass["Text Classification Tests"]
        ModelFunc["Model Functionality Tests"]
        Quant["Quantization Tests"]
    end
```

Sources: [runtests.py:22](), [runtests.py:53-58]()

### Features Tested

Integration tests cover:

- Training word embeddings (CBOW and skipgram models)
- Supervised text classification
- Model evaluation metrics
- Model saving and loading
- Prediction functionality
- Model quantization

## 5. Test Data Management

The `tests/fetch_test_data.sh` script downloads and preprocesses datasets required for integration tests.

### Test Data Organization

```mermaid
flowchart TD
    subgraph "Test Data Structure"
        DataDir["data/ Directory"]
        UnsupervisedData["Unsupervised Datasets"]
        SupervisedData["Supervised Datasets"]
    end
    
    DataDir --> UnsupervisedData
    DataDir --> SupervisedData
    
    UnsupervisedData --> Enwik9["enwik9\n(Wikipedia text)"]
    UnsupervisedData --> RW["rw_queries.txt\n(Word similarity)"]
    
    SupervisedData --> DBPedia["dbpedia.train/test\n(Topic classification)"]
    SupervisedData --> Cooking["cooking.train/valid\n(Tag prediction)"]
    SupervisedData --> YFCC["YFCC100M\n(Multimedia tags)"]
    SupervisedData --> Others["ag_news, sogou_news,\nyelp_review, etc."]
```

Sources: [tests/fetch_test_data.sh:10-152]()

### Datasets Used

1. **Unsupervised Learning Data**:
   - `enwik9`: Wikipedia text for training word embeddings
   - `rw_queries.txt`: Word similarity evaluation queries

2. **Supervised Learning Data**:
   - `dbpedia`: Articles categorized by topic
   - `cooking`: Cooking queries with tags
   - `YFCC100M`: Multimedia dataset with tags
   - Additional datasets: `ag_news`, `sogou_news`, `yelp_review_polarity`, etc.

Sources: [tests/fetch_test_data.sh:33-152]()

## 6. Data Preprocessing

The `fetch_test_data.sh` script performs several preprocessing steps to prepare data for testing.

### Preprocessing Pipeline

```mermaid
flowchart TD
    Download["Download Dataset"] --> Extract["Extract Archive"]
    Extract --> Process["Process Text"]
    Process --> Split["Split Train/Test"]
    
    subgraph "normalize_text Function"
        Lower["Convert to lowercase"]
        Label["Add __label__ prefix"]
        Tokenize["Tokenize punctuation"]
        Shuffle["Shuffle data (myshuf)"]
    end
    
    Process --> Lower --> Label --> Tokenize --> Shuffle
```

Sources: [tests/fetch_test_data.sh:16-25]()

The script contains a `normalize_text()` function that:

- Converts text to lowercase
- Adds the `__label__` prefix for classification datasets
- Tokenizes punctuation properly
- Shuffles data via the `myshuf()` function

Sources: [tests/fetch_test_data.sh:20-25]()

## 7. Running Tests

The `runtests.py` script is the main entry point for running tests.

### Command Line Options

| Option | Description |
|--------|-------------|
| `-u, --unit-tests` | Run unit tests |
| `-i, --integration-tests` | Run integration tests |
| `-v, --verbose` | Set verbosity level (default: 1) |
| `--data-dir` | Specify the directory containing test data |

Sources: [runtests.py:32-49]()

### Example Commands

#### Running Unit Tests

```
python runtests.py --unit-tests
```

#### Running Integration Tests

First, download test data:
```
bash tests/fetch_test_data.sh
```

Then run integration tests:
```
python runtests.py --integration-tests --data-dir /path/to/data
```

#### Running All Tests

```
python runtests.py --unit-tests --integration-tests --data-dir /path/to/data
```

Sources: [runtests.py:52-58]()

## 8. Extending the Test Suite

When adding new functionality to fastText, corresponding tests should be added to ensure correctness:

1. **For Unit Tests**:
   - Add test cases that isolate and verify specific components
   - Test edge cases and error conditions
   - Add to the `fasttext.tests` module

2. **For Integration Tests**:
   - Add end-to-end tests for new features
   - Verify behavior with real datasets
   - Test interactions between components

3. **For Test Data**:
   - If new datasets are needed, update `fetch_test_data.sh`
   - Follow the existing patterns for downloading and preprocessing

Sources: [runtests.py:11-60](), [tests/fetch_test_data.sh:1-204]()

## 9. Test System Implementation

```mermaid
flowchart LR
    subgraph "Test System"
        Runner["runtests.py"]
        
        subgraph "Python Tests"
            PyTest["unittest\nTestLoader/TextTestRunner"]
            FastTextTests["fasttext.tests\nmodule"]
        end
        
        subgraph "Data Management"
            FetchScript["fetch_test_data.sh"]
            DataProcessing["normalize_text()\nmyshuf()"]
        end
    end
    
    Runner --> PyTest
    PyTest --> FastTextTests
    FastTextTests --> TestData["Test Data"]
    FetchScript --> TestData
    FetchScript --> DataProcessing
```

Sources: [runtests.py:26-28](), [tests/fetch_test_data.sh:12-25]()

The test system uses Python's `unittest` framework to run tests. The `runtests.py` script:

1. Parses command line arguments
2. Loads the appropriate test cases
3. Runs the tests with the specified verbosity level
4. Reports test results

Sources: [runtests.py:11-60]()