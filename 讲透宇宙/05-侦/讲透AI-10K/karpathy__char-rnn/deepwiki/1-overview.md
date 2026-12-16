<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/char-rnn · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)

</details>



This document provides an introduction to char-rnn, a character-level language model based on Recurrent Neural Networks (RNNs) implemented in Torch. The system learns to predict the next character in a sequence based on previous characters and can generate new text that stylistically resembles its training data.

For detailed information about installing and using the system, see [Getting Started](#1.1). For a deeper dive into the system architecture, see [System Architecture](#1.2).

## What is char-rnn?

Char-rnn is a multi-layer Recurrent Neural Network implementation for training and sampling from character-level language models. Unlike word-level language models, char-rnn operates at the character level, making it more flexible for modeling arbitrary text without vocabulary constraints.

The system implements three types of RNN architectures:
- Long Short-Term Memory (LSTM) networks
- Gated Recurrent Unit (GRU) networks 
- Basic RNN networks

Sources: [Readme.md:4-6]()

## System Architecture Overview

Char-rnn consists of two main execution pipelines (training and sampling) and several supporting components:

```mermaid
graph TD
    subgraph "Core Components"
        Train["train.lua<br/>Training Pipeline"]
        Sample["sample.lua<br/>Text Generation"]
        DataLoader["CharSplitLMMinibatchLoader<br/>Data Processing"]
    end
    
    subgraph "Model Architectures"
        LSTM["LSTM.lua"]
        GRU["GRU.lua"]
        RNN["RNN.lua"]
    end
    
    subgraph "Utility Modules"
        ModelUtils["model_utils.lua"]
        OneHot["OneHot.lua"]
    end
    
    Input["input.txt<br/>Text Corpus"] --> DataLoader
    DataLoader --> Train
    Train --> |"uses"| LSTM
    Train --> |"uses"| GRU
    Train --> |"uses"| RNN
    Train --> |"saves"| Checkpoint["Model Checkpoint (.t7)"]
    Checkpoint --> Sample
    Checkpoint --> |"optional conversion"| CPUCheckpoint["CPU Checkpoint (.t7)"]
    CPUCheckpoint --> Sample
    Sample --> |"uses"| LSTM
    Sample --> |"uses"| GRU
    Sample --> |"uses"| RNN
    Sample --> GeneratedText["Generated Text"]
    
    Train --> |"uses"| ModelUtils
    Sample --> |"uses"| ModelUtils
    Train --> |"uses"| OneHot
    Sample --> |"uses"| OneHot
```

Sources: [Readme.md:4-10](), [Readme.md:58-62](), [Readme.md:77-84]()

## Main Components

### 1. Training Pipeline (train.lua)

The training pipeline handles data preprocessing, model initialization, and the training loop. It reads input text, processes it through the data loader, trains the selected model architecture, and periodically saves checkpoints.

Key functionalities:
- Processes input text data
- Creates and initializes the model (LSTM, GRU, or RNN)
- Performs training with backpropagation through time
- Evaluates on validation data
- Saves model checkpoints

Sources: [Readme.md:57-74]()

### 2. Text Generation (sample.lua)

The sampling pipeline loads a trained model checkpoint and generates new text character by character. It supports features like temperature control (to adjust randomness) and priming text (to start generation with a specific context).

Key functionalities:
- Loads a trained model from a checkpoint
- Initializes the RNN state
- Generates text character by character
- Applies temperature scaling for controlling randomness
- Supports priming with initial text

Sources: [Readme.md:77-88]()

### 3. Data Processing (CharSplitLMMinibatchLoader)

The data loader handles all text preprocessing tasks, including:
- Converting text to tensors
- Creating a character vocabulary
- Splitting data into training, validation, and test sets
- Organizing data into batches for efficient training

Sources: [Readme.md:48-54]()

### 4. Model Architectures

Char-rnn implements three RNN architectures with increasing complexity:

```mermaid
graph TD
    subgraph "Model Architectures"
        direction LR
        
        subgraph "Basic RNN"
            RNN_in["Input"] --> RNN_process["Simple tanh activation"]
            RNN_process --> RNN_out["Output"]
        end
        
        subgraph "GRU"
            GRU_in["Input"] --> GRU_process["Reset & Update Gates"]
            GRU_process --> GRU_out["Output"]
        end
        
        subgraph "LSTM"
            LSTM_in["Input"] --> LSTM_process["Cell State & Gates<br/>(Input, Forget, Output)"]
            LSTM_process --> LSTM_out["Output"]
        end
    end
    
    RNN_complexity["Complexity: Low"] --- RNN
    GRU_complexity["Complexity: Medium"] --- GRU
    LSTM_complexity["Complexity: High"] --- LSTM
```

Sources: [Readme.md:4-6]()

## Workflow

### Training Workflow

```mermaid
sequenceDiagram
    participant User
    participant DataLoader as "CharSplitLMMinibatchLoader"
    participant Train as "train.lua"
    participant Model as "LSTM/GRU/RNN"
    
    User->>Train: Execute with options (data_dir, rnn_size, etc.)
    Train->>DataLoader: Load and preprocess text data
    DataLoader->>Train: Return processed data batches
    Train->>Model: Initialize selected model architecture
    
    loop For each epoch
        loop For each batch
            Train->>Model: Forward pass
            Model->>Train: Return predictions and loss
            Train->>Model: Backward pass (gradient calculation)
            Train->>Model: Parameter update
        end
        Train->>Train: Evaluate on validation data
        Train->>User: Save checkpoint (with loss info)
    end
```

Sources: [Readme.md:58-74]()

### Sampling Workflow

```mermaid
sequenceDiagram
    participant User
    participant Sample as "sample.lua"
    participant Model as "Loaded Model"
    
    User->>Sample: Execute with checkpoint and options
    Sample->>Model: Load model from checkpoint
    Sample->>Model: Initialize state (with prime text if provided)
    
    loop For specified length
        Sample->>Model: Forward pass with current character
        Model->>Sample: Return probability distribution
        Sample->>Sample: Apply temperature scaling
        Sample->>Sample: Sample next character
        Sample->>User: Output generated character
    end
```

Sources: [Readme.md:77-90]()

## Key Features

### 1. Multiple Model Architectures

Char-rnn supports three different RNN architectures, each with their own characteristics:

| Architecture | Description | When to Use |
|--------------|-------------|------------|
| Basic RNN | Simplest architecture with a single activation function | Small datasets, baseline testing |
| GRU | Uses reset and update gates to better capture dependencies | Medium complexity tasks |
| LSTM | Uses cell state and multiple gates for best performance on complex patterns | Large datasets, complex text patterns |

Sources: [Readme.md:4-6]()

### 2. Checkpoint Management

The system saves checkpoints during training that can be used for:
- Resuming training from a previous state
- Text generation (sampling)
- Model inspection and analysis

Checkpoints include the model architecture, parameters, and performance metrics (like validation loss).

Sources: [Readme.md:70-74](), [Readme.md:90-96]()

### 3. GPU and CPU Support

Char-rnn can run on both:
- NVIDIA GPUs (via CUDA) for faster training
- CPUs for broader compatibility
- OpenCL support for non-NVIDIA GPUs

The system includes utilities to convert checkpoints between GPU and CPU formats.

Sources: [Readme.md:32-44](), [Readme.md:90-96]()

### 4. Text Generation Control

When generating text, the system provides options to control the output:
- **Temperature**: Controls randomness in generation (lower values produce more conservative text, higher values more diverse but potentially less coherent text)
- **Prime text**: Allows generation to start with specific context
- **Length**: Controls how many characters to generate

Sources: [Readme.md:84-88]()

## Practical Considerations

For best results:
- Dataset size matters: Larger datasets (>1MB) yield better results
- Model size should roughly match dataset size
- Monitor training vs. validation loss to detect overfitting
- Try different dropout values for regularization
- Choose the checkpoint with the lowest validation loss for generation

Sources: [Readme.md:102-126]()

---

