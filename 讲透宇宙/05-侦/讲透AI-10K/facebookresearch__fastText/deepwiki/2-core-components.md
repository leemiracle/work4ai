<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/fastText · page 2 Core Components · fetched 2026-11-19 -->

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

