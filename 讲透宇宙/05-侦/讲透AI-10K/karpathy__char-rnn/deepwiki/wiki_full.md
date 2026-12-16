# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [sample.lua](sample.lua)
- [train.lua](train.lua)

</details>



This document explains how to set up, install, and begin using the char-rnn system. It covers installation of dependencies, data preparation, training a model, and generating text. For a high-level overview of the system architecture, see [System Architecture](#1.2).

## System Overview

char-rnn is a character-level language model based on Recurrent Neural Networks. It takes text as input, learns to predict the next character in a sequence, and can then generate new text character by character in a style similar to the training data.

```mermaid
flowchart LR
    subgraph "Input"
        text["Text Data (input.txt)"]
    end
    
    subgraph "Processing"
        train["train.lua"]
        models["Model (LSTM/GRU/RNN)"]
        checkpoint["Checkpoint (.t7)"]
    end
    
    subgraph "Output"
        sample["sample.lua"]
        generated["Generated Text"]
    end
    
    text --> train
    train --> models
    models --> checkpoint
    checkpoint --> sample
    sample --> generated
```

Sources: [Readme.md:4-6](), [train.lua:2-14](), [sample.lua:2-9]()

## System Requirements

The char-rnn system has the following dependencies:

| Requirement | Purpose | Required/Optional |
|-------------|---------|-------------------|
| Lua | Programming language | Required |
| Torch | Deep learning framework | Required |
| nngraph | Neural network graph package | Required |
| optim | Optimization package | Required |
| nn | Neural network package | Required |
| CUDA Toolkit + cunn/cutorch | GPU acceleration (NVIDIA) | Optional |
| OpenCL + clnn/cltorch | GPU acceleration (e.g., ATI) | Optional |

Sources: [Readme.md:12-44](), [train.lua:16-20](), [sample.lua:11-15]()

## Installation

Follow these steps to install char-rnn and its dependencies:

1. Install Torch (if not already installed):

```
curl -s https://raw.githubusercontent.com/torch/ezinstall/master/install-deps | bash
git clone https://github.com/torch/distro.git ~/torch --recursive
cd ~/torch
./install.sh
source ~/.bashrc
```

2. Install required Lua packages:

```
luarocks install nngraph
luarocks install optim
luarocks install nn
```

3. For GPU support (optional):
   - NVIDIA GPU users:
   ```
   luarocks install cutorch
   luarocks install cunn
   ```
   
   - OpenCL users (e.g., ATI cards):
   ```
   luarocks install cltorch
   luarocks install clnn
   ```

4. Clone the char-rnn repository:
```
git clone https://github.com/karpathy/char-rnn
cd char-rnn
```

Sources: [Readme.md:14-44]()

## Data Preparation

```mermaid
flowchart TD
    data["Input Text (input.txt)"] --> folder["data/your_folder/input.txt"]
    folder --> |"First run"| preprocessing["CharSplitLMMinibatchLoader"]
    preprocessing --> vocab["vocab.t7"]
    preprocessing --> tensor["data.t7"]
    vocab --> training["Training Pipeline"]
    tensor --> training
```

Before training a model, you need to prepare your text data:

1. Create a folder for your dataset in the `data/` directory
2. Place your text file, named `input.txt`, inside this folder
3. The system will automatically preprocess the file on first run

For example:
```
mkdir -p data/my_dataset
cp path/to/your/text data/my_dataset/input.txt
```

**Note on dataset size:**
- Small datasets (<1MB) may lead to poor learning
- For medium datasets (1-2MB), the default settings work well
- For larger datasets (>2MB), consider increasing model size with `rnn_size` parameter

Sources: [Readme.md:48-54](), [train.lua:110-114]()

## Basic Training

To train a model on your data, use `train.lua` with appropriate parameters:

```
th train.lua -data_dir data/your_dataset -gpuid -1
```

Key parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| -data_dir | data/tinyshakespeare | Path to your data directory |
| -rnn_size | 128 | Size of RNN internal state |
| -num_layers | 2 | Number of layers in the model |
| -model | lstm | Model type (lstm, gru, or rnn) |
| -batch_size | 50 | Number of sequences to train on in parallel |
| -seq_length | 50 | Number of timesteps to unroll for |
| -gpuid | 0 | GPU device ID (-1 for CPU) |
| -opencl | 0 | Use OpenCL (1) instead of CUDA (0) |

Example for a larger model:
```
th train.lua -data_dir data/my_dataset -rnn_size 512 -num_layers 3 -dropout 0.3
```

During training, the system will periodically:
- Report training loss
- Evaluate on validation data
- Save model checkpoints to the `cv/` directory

The checkpoint filenames include the epoch number and validation loss (e.g., `lm_lstm_epoch0.95_2.0681.t7`).

Sources: [Readme.md:56-75](), [train.lua:30-65](), [train.lua:337-355]()

## Generating Text

To generate text from a trained model, use `sample.lua` with a checkpoint file:

```
th sample.lua cv/your_checkpoint.t7 -gpuid -1
```

Key parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| -length | 2000 | Number of characters to generate |
| -temperature | 1 | Controls randomness (lower = more conservative) |
| -primetext | "" | Starting text to "seed" the generation |
| -gpuid | 0 | GPU device ID (-1 for CPU) |
| -sample | 1 | Sampling strategy (1 = sample, 0 = argmax) |

Example with temperature and prime text:
```
th sample.lua cv/best_model.t7 -temperature 0.7 -primetext "Once upon a time" -length 5000
```

**Note on GPU/CPU compatibility**: If you trained on GPU but want to sample on CPU, you need to convert the checkpoint first:
```
th convert_gpu_cpu_checkpoint.lua cv/your_checkpoint.t7
th sample.lua cv/your_checkpoint.t7_cpu.t7 -gpuid -1
```

Sources: [Readme.md:77-97](), [sample.lua:20-35](), [sample.lua:136-160]()

## Complete Workflow

```mermaid
sequenceDiagram
    participant User
    participant DataLoader as "CharSplitLMMinibatchLoader"
    participant Train as "train.lua"
    participant Model as "LSTM/GRU/RNN"
    participant Checkpoint as "Model Checkpoint (.t7)"
    participant Sample as "sample.lua"
    
    User->>DataLoader: Prepare input.txt
    DataLoader->>DataLoader: Process text to tensors
    DataLoader->>Train: Provide batched data
    Train->>Model: Initialize model
    
    loop Training
        Train->>Model: Forward pass
        Model->>Train: Loss
        Train->>Model: Backward pass (update weights)
        Train->>Checkpoint: Periodically save checkpoints
    end
    
    User->>Sample: Select best checkpoint
    Sample->>Checkpoint: Load model
    Sample->>Sample: Initialize state
    
    loop Sampling
        Sample->>Model: Generate next character
        Model->>Sample: Character probabilities
        Sample->>Sample: Select character (sampling/argmax)
    end
    
    Sample->>User: Generated text
```

Sources: [train.lua:254-301](), [train.lua:303-373](), [sample.lua:136-160]()

## Troubleshooting Tips

Common issues and solutions:

1. **Out of memory errors**: Reduce batch size or sequence length with `-batch_size` and `-seq_length`

2. **Poor generation quality**:
   - Train for more epochs
   - Try different temperature values during sampling
   - Use a larger model (increase `rnn_size` or `num_layers`)
   - Ensure you have sufficient training data

3. **Training loss vs. validation loss**:
   - If validation loss >> training loss: model is overfitting, try increasing dropout
   - If validation loss ≈ training loss but both high: model is underfitting, try increasing model size

4. **NaN loss**: Usually indicates a bug or numerical instability. Check the learning rate and try with a different random seed.

Sources: [Readme.md:100-126](), [train.lua:364-372]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [sample.lua](sample.lua)
- [train.lua](train.lua)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the char-rnn system architecture, explaining how the different components interact to implement a character-level language model using recurrent neural networks. It covers the high-level structure of the codebase, the main processing pipelines, and the relationships between key components. For detailed information about training procedures, see [Training Pipeline](#2), and for text generation specifics, see [Text Generation](#3).

## High-Level Overview

The char-rnn system implements a character-level language model that can learn patterns from text data and generate new text in a similar style. The system consists of several interconnected components that handle different aspects of the language modeling process.

```mermaid
flowchart TD
    subgraph "Core Components"
        Train["train.lua<br/>Training Pipeline"]
        Sample["sample.lua<br/>Text Generation"]
        DataLoader["CharSplitLMMinibatchLoader<br/>Data Processing"]
    end
    
    subgraph "Model Architectures"
        LSTM["LSTM.lua<br/>Long Short-Term Memory"]
        GRU["GRU.lua<br/>Gated Recurrent Unit"]
        RNN["RNN.lua<br/>Basic RNN"]
    end
    
    subgraph "Utility Modules"
        ModelUtils["model_utils.lua<br/>Parameter Management"]
        OneHot["OneHot.lua<br/>One-Hot Encoding"]
        Misc["misc.lua<br/>Helper Functions"]
    end
    
    Input["input.txt<br/>Text Corpus"] --> DataLoader
    DataLoader --> Train
    Train --> |"uses"| LSTM
    Train --> |"uses"| GRU
    Train --> |"uses"| RNN
    Train --> |"saves"| Checkpoint["Model Checkpoint (.t7)"]
    Checkpoint --> Sample
    Sample --> |"uses"| LSTM
    Sample --> |"uses"| GRU
    Sample --> |"uses"| RNN
    Sample --> GeneratedText["Generated Text"]
    
    Train --> |"uses"| ModelUtils
    Sample --> |"uses"| ModelUtils
    Train --> |"uses"| OneHot
    Sample --> |"uses"| OneHot
    Train --> |"uses"| Misc
```

Sources: [train.lua:1-376](), [sample.lua:1-162](), [Readme.md:1-141]()

## Core Components

The system consists of three main components that form the backbone of the character-level language model:

1. **Training Pipeline** (`train.lua`): Handles model creation, training loop execution, and checkpoint saving
2. **Text Generation Pipeline** (`sample.lua`): Loads trained models and generates new text character by character
3. **Data Processing** (`CharSplitLMMinibatchLoader`): Manages data loading, preprocessing, and batch creation

### Training Pipeline

The training pipeline is implemented in `train.lua` and serves as the entry point for training a new language model.

```mermaid
flowchart TD
    subgraph "train.lua"
        direction TB
        parseArgs["Parse Command-Line Arguments"]
        createLoader["Create Data Loader"]
        defineModel["Define RNN Model"]
        initState["Initialize RNN State"]
        trainLoop["Training Loop"]
        evalValidation["Evaluate on Validation Set"]
        saveCheckpoint["Save Model Checkpoint"]
        
        parseArgs --> createLoader
        createLoader --> defineModel
        defineModel --> initState
        initState --> trainLoop
        trainLoop --> |"periodically"| evalValidation
        evalValidation --> saveCheckpoint
        saveCheckpoint --> |"feedback"| trainLoop
    end
    
    subgraph "Model Selection"
        modelType{{"model parameter<br/>(lstm/gru/rnn)"}}
        lstm["LSTM Model"]
        gru["GRU Model"]
        rnn["RNN Model"]
        
        modelType --> |"lstm"| lstm
        modelType --> |"gru"| gru
        modelType --> |"rnn"| rnn
    end
    
    defineModel --> modelType
```

Sources: [train.lua:15-29](), [train.lua:110-155](), [train.lua:302-373]()

The training pipeline handles the following tasks:
- Parsing command-line arguments to configure training parameters
- Creating the data loader for processing the text corpus
- Defining the RNN model architecture (LSTM, GRU, or RNN)
- Initializing the RNN state
- Running the training loop with forward and backward passes
- Periodically evaluating the model on validation data
- Saving model checkpoints with performance metrics

Key sections of the training pipeline:
- Model definition: [train.lua:118-155]()
- Initial state creation: [train.lua:157-167]()
- Parameter initialization: [train.lua:177-196]()
- Training loop: [train.lua:302-373]()
- Evaluation function: [train.lua:221-251]()

### Text Generation Pipeline

The text generation (sampling) pipeline is implemented in `sample.lua` and uses a trained model to generate new text character by character.

```mermaid
flowchart TD
    subgraph "sample.lua"
        loadModel["Load Model Checkpoint"]
        initState["Initialize RNN State"]
        seedText["Process Seed Text (if provided)"]
        samplingLoop["Character Sampling Loop"]
        outputText["Output Generated Text"]
        
        loadModel --> initState
        initState --> seedText
        seedText --> samplingLoop
        samplingLoop --> outputText
    end
    
    subgraph "Character Selection"
        sampleOpt{{"sample parameter<br/>(0 or 1)"}}
        argmax["Use Argmax (Deterministic)"]
        probSample["Sample from Distribution"]
        tempScale["Apply Temperature Scaling"]
        
        sampleOpt --> |"0"| argmax
        sampleOpt --> |"1"| tempScale
        tempScale --> probSample
    end
    
    samplingLoop --> sampleOpt
```

Sources: [sample.lua:10-35](), [sample.lua:82-161]()

The text generation pipeline performs these tasks:
- Loading a trained model checkpoint
- Initializing the RNN state to all zeros
- Processing seed text (if provided) to prime the model
- Running a loop to sample characters one by one
- Applying temperature scaling to control randomness
- Outputting the generated text

Key sections of the sampling pipeline:
- Model loading: [sample.lua:82-89]()
- State initialization: [sample.lua:96-109]()
- Seed text processing: [sample.lua:111-134]()
- Character sampling loop: [sample.lua:137-160]()

### Data Processing

The data processing component is implemented in `CharSplitLMMinibatchLoader`, which handles the loading, preprocessing, and batching of text data.

```mermaid
flowchart TD
    subgraph "CharSplitLMMinibatchLoader"
        checkData["Check for Preprocessed Data"]
        processRawText["Process Raw Text"]
        createVocab["Create Character Vocabulary"]
        textToTensor["Convert Text to Tensor"]
        createBatches["Create Mini-batches"]
        splitData["Split into Train/Val/Test"]
        
        checkData --> |"not available"| processRawText
        processRawText --> createVocab
        createVocab --> textToTensor
        textToTensor --> createBatches
        checkData --> |"available"| createBatches
        createBatches --> splitData
    end
    
    rawData["input.txt<br/>Raw Text Data"] --> checkData
    splitData --> trainData["Training Data"]
    splitData --> valData["Validation Data"] 
    splitData --> testData["Test Data"]
    
    trainData --> nextBatch["next_batch() Method"]
    valData --> nextBatch
    testData --> nextBatch
```

Sources: [train.lua:110-112](), [train.lua:262-264]()

The data processing component handles:
- Reading the raw text data from an input file
- Creating a character-level vocabulary
- Converting characters to numerical indices
- Reshaping data into mini-batches for efficient training
- Splitting data into training, validation, and test sets
- Providing methods to iterate through batches

## Model Architectures

The system supports three different recurrent neural network architectures: LSTM, GRU, and basic RNN. The model to use is specified via the `model` parameter during training.

```mermaid
flowchart TD
    subgraph "Models"
        model{{"model parameter"}}
        lstmPath["LSTM.lua Implementation"]
        gruPath["GRU.lua Implementation"]
        rnnPath["RNN.lua Implementation"]
        
        model --> |"lstm"| lstmPath
        model --> |"gru"| gruPath
        model --> |"rnn"| rnnPath
    end
    
    subgraph "LSTM Architecture"
        lstmIn["Input"] --> lstmGates["Input/Forget/Output/Cell Gates"]
        lstmGates --> lstmCell["Cell State Update"]
        lstmCell --> lstmOut["Output and Next State"]
    end
    
    subgraph "GRU Architecture"
        gruIn["Input"] --> gruGates["Reset/Update Gates"]
        gruGates --> gruCandidate["Candidate Hidden State"]
        gruCandidate --> gruOut["Output and Next State"]
    end
    
    subgraph "RNN Architecture"
        rnnIn["Input"] --> rnnTransform["Linear Transformations"]
        rnnTransform --> rnnNonlinear["Non-linearity (tanh)"]
        rnnNonlinear --> rnnOut["Output and Next State"]
    end
    
    lstmPath --> lstmIn
    gruPath --> gruIn
    rnnPath --> rnnIn
```

Sources: [train.lua:147-153](), [train.lua:164-166]()

The model architectures differ in complexity and capabilities:

| Architecture | Description | Parameters | Advantages |
|--------------|-------------|------------|------------|
| LSTM | Long Short-Term Memory | 4 gates per cell | Best at capturing long-term dependencies |
| GRU | Gated Recurrent Unit | 2 gates per cell | Simpler than LSTM with similar performance |
| RNN | Basic RNN | No gates | Simplest architecture, faster training |

The model selection is handled in the training pipeline:
```lua
if opt.model == 'lstm' then
    protos.rnn = LSTM.lstm(vocab_size, opt.rnn_size, opt.num_layers, opt.dropout)
elseif opt.model == 'gru' then
    protos.rnn = GRU.gru(vocab_size, opt.rnn_size, opt.num_layers, opt.dropout)
elseif opt.model == 'rnn' then
    protos.rnn = RNN.rnn(vocab_size, opt.rnn_size, opt.num_layers, opt.dropout)
end
```

Sources: [train.lua:147-153]()

## Parameter Management and Utility Components

The system includes several utility components that support the main processing pipelines:

### Parameter Management (`model_utils`)

The `model_utils` module provides utilities for managing the parameters of the RNN models:

```mermaid
flowchart LR
    subgraph "model_utils.lua"
        combineParams["combine_all_parameters()"]
        cloneMany["clone_many_times()"]
    end
    
    protos["RNN Prototypes"] --> combineParams
    combineParams --> params["Flattened Parameters"]
    params --> gradParams["Gradient Parameters"]
    
    proto["Single RNN Cell Prototype"] --> cloneMany
    cloneMany --> clones["Multiple Time-step Clones"]
```

Sources: [train.lua:178](), [train.lua:199-203]()

The parameter management module handles:
- Combining parameters from different network modules into a single tensor
- Cloning the RNN prototypes for multiple time steps in the sequence
- Managing parameter initialization and sharing

### One-Hot Encoding (`OneHot`)

The `OneHot` module implements one-hot encoding for character inputs:

```mermaid
flowchart LR
    subgraph "OneHot.lua"
        encodeChar["encodeOneHot()"]
    end
    
    charIndex["Character Index"] --> encodeChar
    encodeChar --> oneHotVector["One-Hot Vector"]
```

Sources: [train.lua:22](), [sample.lua:17]()

The one-hot encoding module converts character indices to one-hot vectors for input to the RNN models.

## System Workflow

The overall workflow of the system involves two main phases: training and sampling (text generation).

```mermaid
sequenceDiagram
    participant User
    participant Train as train.lua
    participant DataLoader as CharSplitLMMinibatchLoader
    participant Model as RNN Model
    participant Sample as sample.lua
    
    User->>Train: Execute with input corpus
    Train->>DataLoader: Create and load data
    DataLoader->>Train: Return processed data
    
    loop Training
        Train->>Model: Forward pass (batch)
        Model->>Train: Return predictions
        Train->>Model: Backward pass
        Model->>Train: Return gradients
        Train->>Train: Update parameters
    end
    
    Train->>User: Save model checkpoints
    
    User->>Sample: Execute with checkpoint
    Sample->>Model: Load parameters
    
    loop Sampling
        Sample->>Model: Forward pass (1 char)
        Model->>Sample: Return prediction
        Sample->>Sample: Select next character
        Sample->>User: Output character
    end
```

Sources: [train.lua:302-373](), [sample.lua:137-160]()

### Key Interactions

1. **Data Flow in Training**:
   - Raw text data → DataLoader → Training batches → Model → Loss computation → Parameter updates

2. **Data Flow in Sampling**:
   - Model checkpoint → Sample → Character generation → Output text

3. **State Management**:
   - Both training and sampling maintain and update the RNN state across time steps
   - Training operates on batches of sequences
   - Sampling processes one character at a time

## Checkpoint Management

The system saves and loads model checkpoints to persist trained models and resume training.

```mermaid
flowchart TD
    subgraph "Checkpoint Operations"
        saveCP["Save Checkpoint<br/>(train.lua)"]
        loadCP["Load Checkpoint<br/>(sample.lua)"]
        convertCP["Convert GPU to CPU<br/>(convert_gpu_cpu_checkpoint.lua)"]
        inspectCP["Inspect Checkpoint<br/>(inspect_checkpoint.lua)"]
    end
    
    train["Training Process"] --> saveCP
    saveCP --> checkpoint["Model Checkpoint (.t7)"]
    checkpoint --> loadCP
    checkpoint --> convertCP
    checkpoint --> inspectCP
    
    convertCP --> cpuCheckpoint["CPU Checkpoint (.t7)"]
    cpuCheckpoint --> loadCP
    
    loadCP --> sample["Sampling Process"]
```

Sources: [train.lua:343-354](), [sample.lua:82-88](), [Readme.md:69-72](), [Readme.md:90-97]()

The checkpoint contains:
- Model parameters and architecture
- Training options and configuration
- Vocabulary mapping
- Training and validation loss history

This allows for:
- Resuming training from a previous checkpoint
- Using trained models for text generation
- Converting models between GPU and CPU formats
- Inspecting model details and performance metrics

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.lua](train.lua)
- [util/CharSplitLMMinibatchLoader.lua](util/CharSplitLMMinibatchLoader.lua)

</details>



This document explains the training pipeline in char-rnn, which is implemented in the `train.lua` file. The training pipeline handles data loading, model initialization, optimization, and checkpointing for character-level language models. For information about the text generation process, see [Text Generation](#3).

## Overview

The training pipeline loads a text corpus, processes it into batches of character sequences, initializes a recurrent neural network model (LSTM, GRU, or basic RNN), trains it using backpropagation through time (BPTT), and periodically evaluates and saves model checkpoints.

```mermaid
flowchart TD
    subgraph "char-rnn Training Pipeline"
        Input["input.txt"] --> DataLoader["CharSplitLMMinibatchLoader"]
        DataLoader --> |"x_batches,<br/>y_batches"| Training["Training Loop"]
        
        ModelInit["Model Initialization"] --> |"protos.rnn"| Training
        ModelInit --> |"init_state"| Training
        
        Training --> |"periodic<br/>evaluation"| Validation["Validation"]
        Validation --> |"val_loss"| Checkpoint["Save Checkpoint"]
        
        OptimConfig["Optimization Config<br/>rmsprop"]-->Training
    end
```

Sources: [train.lua:1-376]()

## Data Processing

The training pipeline uses `CharSplitLMMinibatchLoader` to process the input text file. This loader performs several key functions:

1. Reads the input text file and creates a character vocabulary
2. Converts the text into a tensor of character indices
3. Reshapes the data into batches for efficient training
4. Splits the data into training, validation, and test sets

```mermaid
flowchart TD
    subgraph "CharSplitLMMinibatchLoader"
        Input["input.txt"] --> CheckFiles{"Check if preprocessed<br/>files exist"}
        
        CheckFiles -->|"No/Stale"| TextToTensor["text_to_tensor()"]
        CheckFiles -->|"Yes/Current"| LoadTensor["Load data.t7"]
        
        TextToTensor --> CreateVocab["Create vocabulary mapping"]
        CreateVocab --> ConvertData["Convert characters to tensor"]
        ConvertData --> SaveFiles["Save vocab.t7 and data.t7"]
        SaveFiles --> LoadTensor
        
        LoadTensor --> Reshape["Reshape data into batches"]
        Reshape --> SplitData["Split into train/val/test sets"]
        
        SplitData --> Loader["Loader object with<br/>x_batches, y_batches"]
    end
```

Sources: [util/CharSplitLMMinibatchLoader.lua:1-180](), [train.lua:110-114]()

## Model Initialization

Before training begins, the pipeline initializes the RNN model based on the selected architecture:

1. Creates a model prototype according to the specified architecture (LSTM, GRU, or RNN)
2. Initializes model parameters randomly or loads them from a checkpoint
3. For LSTM models, sets forget gate biases to 1.0 to encourage remembering
4. Creates clones of the model for each timestep in the sequence
5. Initializes the hidden/cell states to zeros

```mermaid
flowchart TD
    subgraph "Model Initialization"
        ModelSelect{"Model Selection<br/>opt.model"} -->|"lstm"| LSTM["LSTM.lstm()"]
        ModelSelect -->|"gru"| GRU["GRU.gru()"]
        ModelSelect -->|"rnn"| RNN["RNN.rnn()"]
        
        LSTM & GRU & RNN --> Proto["protos.rnn"]
        
        InitParams{"Initialization Mode"} -->|"random"| RandomInit["Uniform(-0.08, 0.08)"]
        InitParams -->|"checkpoint"| LoadParams["Load from checkpoint"]
        
        RandomInit & LoadParams --> Params["params"]
        
        Proto --> CloneModels["Clone Models<br/>model_utils.clone_many_times()"]
        CloneModels --> ModelClones["clones.rnn[1..seq_length]"]
        
        InitState["Initialize State<br/>torch.zeros()"] --> StateList["init_state"]
    end
```

Sources: [train.lua:118-203]()

## Training Loop

The core of the training pipeline is the training loop, which:

1. Iterates for a specified number of epochs
2. Fetches minibatches of sequence data
3. Performs forward and backward passes through the RNN
4. Updates model parameters using RMSProp
5. Periodically evaluates on validation data and saves checkpoints
6. Applies learning rate decay schedule

```mermaid
flowchart TD
    subgraph "Training Loop"
        Iterations["iterations = opt.max_epochs * loader.ntrain"] --> LoopStart["for i = 1, iterations"]
        
        LoopStart --> GetBatch["loader:next_batch(1)<br/>prepro(x,y)"]
        GetBatch --> Forward["Forward Pass<br/>clones.rnn[t]:forward()"]
        Forward --> ComputeLoss["Loss Calculation<br/>clones.criterion[t]:forward()"]
        ComputeLoss --> Backward["Backward Pass<br/>clones.criterion[t]:backward()<br/>clones.rnn[t]:backward()"]
        Backward --> GradClip["Gradient Clipping<br/>grad_params:clamp()"]
        GradClip --> OptimUpdate["RMSProp Update<br/>optim.rmsprop()"]
        
        OptimUpdate --> CheckEval{"i % opt.eval_val_every == 0"}
        CheckEval -->|"Yes"| Evaluate["eval_split(2)<br/>(Validation)"]
        Evaluate --> SaveCheckpoint["Save Checkpoint<br/>torch.save()"]
        
        CheckEval -->|"No"| CheckEpoch{"End of epoch?"}
        CheckEpoch -->|"Yes"| LRDecay["Apply Learning Rate Decay"]
        CheckEpoch -->|"No"| LoopStart
        LRDecay --> LoopStart
        
        SaveCheckpoint --> LoopStart
    end
```

Sources: [train.lua:253-373]()

## Evaluation Process

The training pipeline includes an evaluation function `eval_split()` that:

1. Resets the batch pointer for the specified split (training, validation, or test)
2. Forward passes through the network without updating parameters
3. Calculates loss over the entire split or a specified number of batches
4. Returns the average loss

```mermaid
flowchart TD
    subgraph "eval_split Function"
        FnStart["eval_split(split_index, max_batches)"] --> ResetPointer["loader:reset_batch_pointer()"]
        ResetPointer --> InitState["Initialize rnn_state"]
        
        InitState --> BatchLoop["for i = 1, n (batches)"]
        BatchLoop --> GetBatch["loader:next_batch(split_index)"]
        GetBatch --> PrepBatch["prepro(x, y)"]
        
        PrepBatch --> SeqLoop["for t = 1, opt.seq_length"]
        SeqLoop --> Evaluate["clones.rnn[t]:evaluate()"]
        Evaluate --> Forward["Forward Pass"]
        Forward --> CalcLoss["Calculate Loss"]
        
        CalcLoss --> UpdateState["Update rnn_state"]
        UpdateState --> SeqLoop
        
        SeqLoop --> |"end seq loop"| CarryState["Carry over rnn_state"]
        CarryState --> BatchLoop
        
        BatchLoop --> |"end batch loop"| NormalizeLoss["Normalize Loss"]
        NormalizeLoss --> ReturnLoss["Return loss"]
    end
```

Sources: [train.lua:222-251]()

## Optimization and Backpropagation

The training pipeline uses the `feval` function to compute loss and gradients for optimization:

1. Fetches a minibatch from the training data
2. Performs a forward pass through the sequence
3. Accumulates loss for each timestep
4. Performs a backward pass to compute gradients
5. Applies gradient clipping to prevent exploding gradients
6. Returns the loss and gradient parameters for the optimizer

```mermaid
flowchart TD
    subgraph "feval Function (Optimization)"
        FnStart["feval(x)"] --> ZeroGrad["grad_params:zero()"]
        ZeroGrad --> GetBatch["loader:next_batch(1)<br/>prepro(x,y)"]
        GetBatch --> InitState["Initialize rnn_state"]
        
        InitState --> ForwardLoop["for t = 1, opt.seq_length"]
        ForwardLoop --> Training["clones.rnn[t]:training()"]
        Training --> Forward["Forward Pass"]
        Forward --> SaveState["Save State"]
        SaveState --> AccumLoss["Accumulate Loss"]
        AccumLoss --> ForwardLoop
        
        ForwardLoop --> |"end forward"| NormLoss["Normalize Loss"]
        NormLoss --> BackwardInit["Initialize drnn_state"]
        
        BackwardInit --> BackwardLoop["for t = opt.seq_length, 1, -1"]
        BackwardLoop --> BackCriterion["clones.criterion[t]:backward()"]
        BackCriterion --> BackModel["clones.rnn[t]:backward()"]
        BackModel --> PropGradient["Propagate Gradients"]
        PropGradient --> BackwardLoop
        
        BackwardLoop --> |"end backward"| TransferState["Transfer Final State to Initial"]
        TransferState --> ClipGrad["Clip Gradients"]
        ClipGrad --> Return["Return loss, grad_params"]
    end
```

Sources: [train.lua:253-301]()

## Checkpoint Management

The training pipeline periodically saves checkpoints containing:

1. Model prototypes (`protos`)
2. Training options (`opt`)
3. Training and validation loss history
4. Current iteration and epoch
5. Character vocabulary mapping

Checkpoints are saved in the specified checkpoint directory with filenames that include the model type, epoch, and validation loss.

```mermaid
flowchart TD
    subgraph "Checkpoint Management"
        Eval["Evaluate Validation"] --> ValLoss["val_loss"]
        ValLoss --> FormatPath["Format Checkpoint Path<br/>lm_{savefile}_epoch{epoch}_{val_loss}.t7"]
        
        FormatPath --> CreateCheckpoint["Create Checkpoint Table"]
        
        CreateCheckpoint --> AddProtos["Add protos"]
        AddProtos --> AddOpt["Add opt"]
        AddOpt --> AddLosses["Add loss history"]
        AddLosses --> AddState["Add iteration/epoch"]
        AddState --> AddVocab["Add vocab_mapping"]
        
        AddVocab --> SaveFile["torch.save(savefile, checkpoint)"]
    end
```

Sources: [train.lua:337-354]()

## Learning Rate Scheduling

The training pipeline implements learning rate decay:

1. Starts with the initial learning rate specified by `opt.learning_rate`
2. After `opt.learning_rate_decay_after` epochs, begins decaying the learning rate
3. Multiplies the learning rate by `opt.learning_rate_decay` at the end of each epoch
4. Updates the learning rate in the optimizer state

```mermaid
flowchart TD
    subgraph "Learning Rate Decay"
        CheckEpoch{"i % loader.ntrain == 0"} -->|"Yes"| CheckDecay{"opt.learning_rate_decay < 1"}
        CheckDecay -->|"Yes"| CheckAfter{"epoch >= opt.learning_rate_decay_after"}
        
        CheckAfter -->|"Yes"| GetFactor["decay_factor = opt.learning_rate_decay"]
        GetFactor --> ApplyDecay["optim_state.learningRate = <br/>optim_state.learningRate * decay_factor"]
        
        CheckAfter -->|"No"| Skip["Skip Decay"]
        CheckDecay -->|"No"| Skip
        CheckEpoch -->|"No"| Skip
    end
```

Sources: [train.lua:328-335]()

## Full Training Pipeline Integration

This diagram shows how all components of the training pipeline interact to form the complete training system:

```mermaid
flowchart TD
    subgraph "Complete Training Pipeline"
        Input["input.txt"] --> DataLoader["CharSplitLMMinibatchLoader.create()"]
        DataLoader --> |"x_batches,y_batches"| TrainLoop["Training Loop"]
        
        ConfigSetup["Command-line Options<br/>cmd:parse()"] --> |"opt"| ModelConfig["Model Configuration"]
        ConfigSetup --> |"opt"| DataLoader
        ConfigSetup --> |"opt"| OptimConfig["Optimization Config"]
        
        ModelConfig --> ModelType{"opt.model"}
        
        ModelType -->|"lstm"| LSTMInit["LSTM.lstm()"]
        ModelType -->|"gru"| GRUInit["GRU.gru()"]
        ModelType -->|"rnn"| RNNInit["RNN.rnn()"]
        
        LSTMInit & GRUInit & RNNInit --> ModelProto["protos.rnn"]
        ModelProto --> ModelClone["model_utils.clone_many_times()"]
        ModelClone --> ClonedModels["clones.rnn[]"]
        
        ClonedModels --> TrainLoop
        OptimConfig --> |"optim_state"| TrainLoop
        
        TrainLoop --> |"feval"| OptimStep["optim.rmsprop()"]
        OptimStep --> |"updated params"| TrainLoop
        
        TrainLoop --> |"periodic"| Evaluation["eval_split()"]
        Evaluation --> |"val_loss"| SaveCheckpoint["Save Checkpoint"]
        SaveCheckpoint --> |"checkpoint"| TrainLoop
        
        TrainLoop --> |"epoch complete"| LRDecay["Learning Rate Decay"]
        LRDecay --> |"updated optim_state"| TrainLoop
    end
```

Sources: [train.lua:1-376](), [util/CharSplitLMMinibatchLoader.lua:1-180]()

## Command-Line Interface

The training pipeline is configured through command-line options that control all aspects of training:

| Category | Option | Default | Description |
|----------|--------|---------|-------------|
| **Data** | `-data_dir` | `data/tinyshakespeare` | Directory containing input.txt file |
| **Model** | `-rnn_size` | 128 | Size of RNN internal state |
| | `-num_layers` | 2 | Number of layers in the RNN |
| | `-model` | `lstm` | Model type: lstm, gru, or rnn |
| **Optimization** | `-learning_rate` | 2e-3 | Initial learning rate |
| | `-learning_rate_decay` | 0.97 | Learning rate decay factor |
| | `-learning_rate_decay_after` | 10 | Epoch after which to start decaying learning rate |
| | `-decay_rate` | 0.95 | Decay rate for RMSProp |
| | `-dropout` | 0 | Dropout probability (0 = no dropout) |
| | `-seq_length` | 50 | Number of timesteps to unroll for |
| | `-batch_size` | 50 | Number of sequences to train in parallel |
| | `-max_epochs` | 50 | Number of full passes through the training data |
| | `-grad_clip` | 5 | Clip gradients at this value |
| **Data Splits** | `-train_frac` | 0.95 | Fraction of data for training |
| | `-val_frac` | 0.05 | Fraction of data for validation |
| **Checkpointing** | `-eval_val_every` | 1000 | Iterations between validation evaluations |
| | `-checkpoint_dir` | `cv` | Directory for saving checkpoints |
| | `-savefile` | `lstm` | Base filename for checkpoints |
| **Hardware** | `-gpuid` | 0 | Which GPU to use (-1 = CPU) |
| | `-opencl` | 0 | Use OpenCL instead of CUDA |

Sources: [train.lua:30-65]()

---

# Page: Command-Line Options

# Command-Line Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [train.lua](train.lua)

</details>



This document provides a comprehensive reference for all command-line options available in the char-rnn system for training character-level language models. These options allow customization of data handling, model architecture, optimization parameters, checkpointing, and hardware utilization.

For information about text generation/sampling parameters, see [Sampling Parameters](#3.1).

## Option Categories

The command-line options in char-rnn are organized into logical categories that control different aspects of the system.

```mermaid
graph TD
    subgraph "Command-Line Options Categories"
        DATA["Data Options"]
        MODEL["Model Parameter Options"]
        OPT["Optimization Options"]
        BOOK["Bookkeeping Options"]
        HARDWARE["GPU/CPU Options"]
    end
    
    DATA --> |"Controls"| DataFlow["Data loading and splitting"]
    MODEL --> |"Defines"| Architecture["Network architecture"]
    OPT --> |"Configures"| Training["Training process"]
    BOOK --> |"Manages"| Logging["Checkpoints and reporting"]
    HARDWARE --> |"Selects"| Execution["Execution environment"]
```

Sources: [train.lua:30-65]()

## Data Options

These options control how the input data is loaded and processed:

| Option | Default | Description |
|--------|---------|-------------|
| `-data_dir` | `data/tinyshakespeare` | Directory containing the input data. Should have an `input.txt` file. |
| `-train_frac` | `0.95` | Fraction of data used for training. |
| `-val_frac` | `0.05` | Fraction of data used for validation. |

The remainder of the data (`1 - train_frac - val_frac`) will be used for testing, if any.

Sources: [train.lua:35-37](), [train.lua:51-53]()

## Model Parameter Options

These options define the architecture and size of the RNN:

| Option | Default | Description |
|--------|---------|-------------|
| `-rnn_size` | `128` | Size of LSTM/GRU/RNN internal state (hidden layer size). |
| `-num_layers` | `2` | Number of layers in the network. |
| `-model` | `lstm` | Type of RNN architecture: `lstm`, `gru`, or `rnn`. |
| `-init_from` | `''` | Path to a checkpoint file to initialize the network from. |

Sources: [train.lua:38-40](), [train.lua:54]()

## Optimization Options

These options control the training process and optimization algorithm:

| Option | Default | Description |
|--------|---------|-------------|
| `-learning_rate` | `2e-3` | Initial learning rate. |
| `-learning_rate_decay` | `0.97` | Factor by which learning rate is multiplied after `-learning_rate_decay_after` epochs. |
| `-learning_rate_decay_after` | `10` | Number of epochs before learning rate decay starts. |
| `-decay_rate` | `0.95` | Decay rate for RMSProp optimizer. |
| `-dropout` | `0` | Dropout rate for regularization (after each RNN hidden layer). |
| `-seq_length` | `50` | Number of timesteps to unroll for during backpropagation through time. |
| `-batch_size` | `50` | Number of sequences to train on in parallel. |
| `-max_epochs` | `50` | Maximum number of epochs to train for. |
| `-grad_clip` | `5` | Threshold for gradient clipping to prevent exploding gradients. |

Sources: [train.lua:42-50]()

## Bookkeeping Options

These options control checkpointing, logging, and debugging:

| Option | Default | Description |
|--------|---------|-------------|
| `-seed` | `123` | Random seed for reproducibility. |
| `-print_every` | `1` | How many steps between printing training loss. |
| `-eval_val_every` | `1000` | How many iterations between evaluating on validation data. |
| `-checkpoint_dir` | `cv` | Directory where checkpoints are written. |
| `-savefile` | `lstm` | Base filename for saving checkpoints. |
| `-accurate_gpu_timing` | `0` | Set to 1 for precise GPU timings (may slow down code). |

Sources: [train.lua:56-61]()

## GPU/CPU Options

These options determine hardware utilization:

| Option | Default | Description |
|--------|---------|-------------|
| `-gpuid` | `0` | Which GPU to use. Set to -1 to use CPU. |
| `-opencl` | `0` | Set to 1 to use OpenCL instead of CUDA. |

Sources: [train.lua:63-64]()

## Options Flow in Training Pipeline

The following diagram illustrates how command-line options influence different components of the training pipeline:

```mermaid
flowchart TD
    subgraph "Command Line Interface"
        options["train.lua Options"]
    end
    
    subgraph "Data Pipeline"
        dataDir["data_dir"]
        trainFrac["train_frac"]
        valFrac["val_frac"]
        seqLength["seq_length"]
        batchSize["batch_size"]
        
        loader["CharSplitLMMinibatchLoader"]
        dataSplit["Data Splitting"]
        batching["Minibatch Creation"]
    end
    
    subgraph "Model Creation"
        modelType["model"]
        rnnSize["rnn_size"]
        numLayers["num_layers"]
        initFrom["init_from"]
        
        rnnProto["RNN/LSTM/GRU Prototype"]
        modelConfig["Network Configuration"]
        modelInit["Parameter Initialization"]
    end
    
    subgraph "Optimization Process"
        learningRate["learning_rate"]
        dropoutRate["dropout"]
        gradClip["grad_clip"]
        
        optim["RMSProp Optimizer"]
        train["Training Loop"]
        validation["Validation Evaluation"]
    end
    
    subgraph "Checkpointing"
        checkpointDir["checkpoint_dir"]
        saveFile["savefile"]
        evalValEvery["eval_val_every"]
        
        saveCheckpoint["Save Checkpoint"]
    end
    
    options --> dataDir
    options --> trainFrac
    options --> valFrac
    options --> seqLength
    options --> batchSize
    options --> modelType
    options --> rnnSize
    options --> numLayers
    options --> initFrom
    options --> learningRate
    options --> dropoutRate
    options --> gradClip
    options --> checkpointDir
    options --> saveFile
    options --> evalValEvery
    
    dataDir --> loader
    trainFrac --> dataSplit
    valFrac --> dataSplit
    loader --> dataSplit
    dataSplit --> batching
    seqLength --> batching
    batchSize --> batching
    
    modelType --> rnnProto
    rnnSize --> modelConfig
    numLayers --> modelConfig
    rnnProto --> modelConfig
    initFrom --> modelInit
    modelConfig --> modelInit
    
    learningRate --> optim
    dropoutRate --> train
    gradClip --> train
    batching --> train
    modelInit --> train
    optim --> train
    
    evalValEvery --> validation
    train --> validation
    validation --> saveCheckpoint
    checkpointDir --> saveCheckpoint
    saveFile --> saveCheckpoint
```

Sources: [train.lua:110-354]()

## Core Option Processing Components

This diagram shows the code components responsible for processing command-line options:

```mermaid
classDiagram
    class CmdLine {
        cmd:text()
        cmd:option()
        cmd:parse()
    }
    
    class OptionProcessor {
        Parse options
        Set default values
        Validate inputs
    }
    
    class SystemComponents {
        CharSplitLMMinibatchLoader
        LSTM/GRU/RNN models
        Training loop
        Checkpointing
    }
    
    CmdLine --> OptionProcessor: provides raw options
    OptionProcessor --> SystemComponents: configures
```

Sources: [train.lua:30-68]()

## Common Usage Patterns

Here are some common usage patterns for the char-rnn command-line options:

### Basic Training on CPU

```
th train.lua -gpuid -1
```

This will train a model on the default tiny Shakespeare dataset using CPU.

### Large Model on GPU

```
th train.lua -data_dir data/my_large_dataset -rnn_size 512 -num_layers 3 -dropout 0.5
```

For larger datasets (>1MB), increasing the model capacity with larger `rnn_size` and more layers improves results.

### Fine-tuning an Existing Model

```
th train.lua -init_from cv/lm_lstm_epoch10.00_1.4321.t7 -learning_rate 1e-3
```

This continues training from a checkpoint with a lower learning rate for fine-tuning.

### Custom Dataset with Longer Sequences

```
th train.lua -data_dir data/my_dataset -seq_length 100 -batch_size 25
```

Increasing sequence length helps the model find longer dependencies in text.

Sources: [Readme.md:58-68](), [Readme.md:107-126]()

## Option Interactions and Constraints

Some command-line options have important interactions:

1. **Memory usage** is primarily determined by the product of `batch_size`, `seq_length`, and `rnn_size`. If you encounter out-of-memory errors, reduce one or more of these values.

2. **Model size and dataset size** should be roughly proportional:
   - Small datasets (<1MB): Use smaller models (default or smaller `rnn_size`)
   - Medium datasets (1-5MB): Default settings work well
   - Large datasets (>5MB): Increase `rnn_size` (e.g., 512 or higher) and potentially `num_layers`

3. **Regularization needs** increase with model size:
   - For larger models, increase `dropout` (e.g., 0.5) to prevent overfitting
   - Monitor the gap between training and validation loss to detect overfitting

4. **Learning rate** may need adjustment:
   - If loss is unstable or NaN, reduce `learning_rate`
   - Adjust `learning_rate_decay` and `learning_rate_decay_after` for longer training

5. **Checkpointing frequency** affects training speed:
   - Decrease `eval_val_every` for faster training but less frequent checkpoints
   - Increase it for more frequent model saving at the cost of slower training

Sources: [Readme.md:70-72](), [Readme.md:100-126]()

## Technical Implementation Details

The command-line options are processed using Torch's `CmdLine` module in [train.lua:30-68](). After parsing, they influence:

1. Data loading via `CharSplitLMMinibatchLoader.create()` [train.lua:111]()
2. Model creation based on `-model` type [train.lua:146-154]()
3. Optimization settings for RMSProp [train.lua:306]()
4. Hardware selection (CPU/GPU) [train.lua:74-108]()
5. Checkpoint naming and saving [train.lua:343-354]() 

The parsed options are also saved with model checkpoints to ensure consistency between training and sampling phases.

---

# Page: Training Loop

# Training Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.lua](train.lua)

</details>



This document explains the core training loop in the char-rnn system, detailing the optimization process, forward and backward computation, and validation mechanism. For information about available training command-line options, see [Command-Line Options](#2.1).

The training loop is implemented in [train.lua]() and forms the central component of the training pipeline that optimizes model parameters to minimize loss on character prediction tasks.

## Overview

The training loop processes batches of character sequences, computes the loss, updates model parameters, and periodically evaluates performance on validation data. It follows the typical recurrent neural network training pattern with backpropagation through time (BPTT).

```mermaid
flowchart TD
    subgraph "Training Loop Structure"
        direction TB
        initialize["Initialize Model State"]
        iterations["Iterate Through Max Epochs"]
        getMinibatch["Get Next Minibatch"]
        fwd["Forward Pass Through RNN"]
        loss["Compute Loss"]
        bwd["Backward Pass (BPTT)"]
        optimize["Update Parameters (RMSprop)"]
        evalCheck{"Time to\nEvaluate?"}
        evaluate["Evaluate on Validation Data"]
        saveCheck["Save Checkpoint"]
        lrDecay["Learning Rate Decay"]
        
        initialize --> iterations
        iterations --> getMinibatch
        getMinibatch --> fwd
        fwd --> loss
        loss --> bwd
        bwd --> optimize
        optimize --> evalCheck
        evalCheck -->|"Yes"| evaluate
        evalCheck -->|"No"| lrDecay
        evaluate --> saveCheck
        saveCheck --> lrDecay
        lrDecay --> iterations
    end
```

Sources: [train.lua:303-373]()

## Core Training Components

The training loop consists of three primary components that work together to train the model:

1. **Forward/Backward Function (`feval`)**: Performs the forward pass to compute loss and the backward pass to calculate gradients
2. **Evaluation Function (`eval_split`)**: Evaluates model performance on a data split
3. **Optimization Loop**: Coordinates the training process across multiple epochs

```mermaid
graph TD
    subgraph "Training Loop Components"
        direction TB
        optLoop["Main Optimization Loop"]
        fevalFunc["feval() Function"]
        evalFunc["eval_split() Function"]
        
        optLoop -->|"Calls for\nParameter Updates"| fevalFunc
        optLoop -->|"Calls Periodically\nfor Validation"| evalFunc
        
        subgraph "feval() Function"
            getMinibatch["Get Minibatch"]
            forwardPass["Forward Pass"]
            lossCalc["Calculate Loss"]
            backwardPass["Backward Pass"]
            gradClip["Gradient Clipping"]
        end
        
        subgraph "eval_split() Function"
            resetPointer["Reset Batch Pointer"]
            forwardOnly["Forward-Only Passes"]
            avgLoss["Calculate Average Loss"]
        end
        
        subgraph "Optimization Loop"
            rmsprop["RMSprop Optimizer"]
            lrDecay["Learning Rate Decay"]
            checkpoints["Save Checkpoints"]
            earlyStopping["Check for Exploding Loss"]
        end
    end
```

Sources: [train.lua:254-301](), [train.lua:222-251](), [train.lua:303-373]()

## Forward and Backward Pass

The `feval` function handles both forward and backward passes through the network for a single minibatch.

### Forward Pass

During the forward pass, the function:
1. Gets a minibatch of character sequences from the data loader
2. Processes each time step in sequence, feeding the output state from one time step to the next
3. Accumulates the loss across all time steps

### Backward Pass

For the backward pass:
1. Computes gradients at each time step in reverse order (backpropagation through time)
2. Propagates error gradients through the network
3. Clips gradients to prevent explosion
4. Returns the accumulated gradients for parameter updates

```mermaid
sequenceDiagram
    participant MB as "Minibatch (x, y)"
    participant State as "RNN State"
    participant RNN as "RNN Modules"
    participant Loss as "Criterion"
    participant Grads as "Gradients"
    
    Note over MB, Grads: Forward Pass
    
    MB->>State: Initialize state
    loop For each time step t
        MB->>RNN: Input x[t] + state[t-1]
        RNN->>State: Update state[t]
        RNN->>Loss: Prediction[t]
        MB->>Loss: Target y[t]
        Loss->>Grads: Accumulate loss
    end
    
    Note over MB, Grads: Backward Pass
    
    loop For each time step t (reverse)
        Loss->>Grads: Compute doutput_t
        Grads->>RNN: Backward through network
        RNN->>State: Update gradient of state
    end
    
    State->>State: Transfer final state to initial state
    Grads->>Grads: Clip gradients
```

Sources: [train.lua:254-301]()

## Evaluation Process

The `eval_split` function evaluates the model on a specific data split (typically validation data):

1. Resets the batch pointer for the specified split
2. Iterates through batches in the split
3. Performs forward-only passes through the network in evaluation mode (disables dropout)
4. Computes the average loss over all batches
5. Returns the validation loss for checkpoint saving and monitoring

```mermaid
flowchart TD
    start["Start Evaluation"]
    reset["Reset Batch Pointer"]
    iterate["Iterate Through Batches"]
    forwardPass["Forward Pass (eval mode)"]
    accumLoss["Accumulate Loss"]
    avgLoss["Calculate Average Loss"]
    finish["Return Loss Value"]
    
    start --> reset
    reset --> iterate
    iterate --> forwardPass
    forwardPass --> accumLoss
    accumLoss --> |"More batches?"| iterate
    accumLoss --> |"All batches processed"| avgLoss
    avgLoss --> finish
```

Sources: [train.lua:222-251]()

## Main Optimization Loop

The main optimization loop coordinates the entire training process:

1. Initializes training state and optimization parameters
2. For each iteration (up to max_epochs × number of training batches):
   - Calls `feval` to get loss and gradients
   - Updates parameters using RMSprop optimizer
   - Tracks training losses
   - Applies learning rate decay at epoch boundaries if specified
   - Periodically evaluates on validation data
   - Saves model checkpoints with validation loss
   - Reports progress and checks for training issues

```mermaid
flowchart TD
    init["Initialize Training State"]
    iterate["Iterate Over Iterations"]
    timer["Start Timer"]
    optim["Call RMSprop Optimizer"]
    track["Track Train Loss"]
    decayCheck{"Epoch complete &\nLR decay enabled?"}
    decay["Decay Learning Rate"]
    evalCheck{"Evaluation interval\nreached?"}
    eval["Evaluate validation loss"]
    save["Save Checkpoint"]
    printCheck{"Print interval\nreached?"}
    print["Print Progress"]
    collectGC{"Garbage collection\ninterval?"}
    gc["Collect Garbage"]
    checkNaN{"Loss is NaN?"}
    checkExplode{"Loss exploding?"}
    halt["Halt Training"]
    continue["Continue to Next Iteration"]
    
    init --> iterate
    iterate --> timer
    timer --> optim
    optim --> track
    track --> decayCheck
    decayCheck -->|"Yes"| decay
    decayCheck -->|"No"| evalCheck
    decay --> evalCheck
    evalCheck -->|"Yes"| eval
    evalCheck -->|"No"| printCheck
    eval --> save
    save --> printCheck
    printCheck -->|"Yes"| print
    printCheck -->|"No"| collectGC
    print --> collectGC
    collectGC -->|"Yes"| gc
    collectGC -->|"No"| checkNaN
    gc --> checkNaN
    checkNaN -->|"Yes"| halt
    checkNaN -->|"No"| checkExplode
    checkExplode -->|"Yes"| halt
    checkExplode -->|"No"| continue
    continue --> iterate
```

Sources: [train.lua:303-373]()

## Integration with RMSprop Optimizer

The training loop uses the RMSprop optimization algorithm (implemented in Torch's `optim` library) to update network parameters based on the gradients computed in the `feval` function.

RMSprop helps manage the learning rate adaptively by:
1. Dividing the gradient by a running average of its recent magnitude
2. Using the configured learning rate and decay rate to control update steps
3. This helps prevent oscillations and allows training to converge more smoothly than basic gradient descent

The optimizer configuration is set in [train.lua:306]() with parameters controlled by command-line options.

Sources: [train.lua:303-373](), [train.lua:314]()

## Checkpoint Saving Logic

The system periodically saves checkpoints during training:

1. Checkpoints are saved at intervals specified by `opt.eval_val_every` (default: every 1000 iterations)
2. Each checkpoint contains:
   - Model prototypes (`protos`)
   - Configuration options (`opt`)
   - Training and validation loss history
   - Current iteration and epoch
   - Character vocabulary mapping
3. Checkpoint filenames include the epoch number and validation loss for easy identification
4. Checkpoints can be used to resume training or for text generation

The checkpoint saving logic is in [train.lua:338-355]().

Sources: [train.lua:338-355]()

## Training Safety Mechanisms

The training loop includes several safety mechanisms to detect and handle training issues:

1. **NaN Detection**: Halts training if the loss becomes NaN (Not a Number), which typically indicates numerical instability issues
2. **Exploding Loss Detection**: Stops training if the loss becomes 3× higher than the initial loss value, signaling unstable training
3. **Gradient Clipping**: Enforces a maximum gradient value (controlled by `opt.grad_clip`) to prevent parameter updates from being too large
4. **Garbage Collection**: Periodically runs Lua's garbage collector to manage memory usage during long training runs

These mechanisms help prevent wasting computation on failing training runs and assist in diagnosing issues.

Sources: [train.lua:299](), [train.lua:361-372]()

## Relationship with Other Components

The training loop interacts with several other components in the char-rnn system:

```mermaid
graph TD
    subgraph "Char-RNN System Components"
        trainLoop["Training Loop"]
        dataLoader["CharSplitLMMinibatchLoader"]
        modelArch["Model Architectures\n(LSTM/GRU/RNN)"]
        optimizer["Optimization (RMSprop)"]
        checkpointSys["Checkpoint System"]
        
        dataLoader -->|"Provides batches"| trainLoop
        trainLoop -->|"Forward/backward through"| modelArch
        trainLoop -->|"Gets updates from"| optimizer
        trainLoop -->|"Saves state to"| checkpointSys
    end
```

Sources: [train.lua:24-28](), [train.lua:110-114](), [train.lua:147-154](), [train.lua:314](), [train.lua:343-354]()

## Performance Considerations

Several factors affect the performance of the training loop:

1. **Batch Size**: Controlled by `opt.batch_size`, affects memory usage and training speed
2. **Sequence Length**: Set via `opt.seq_length`, determines how many time steps to unroll the RNN for BPTT
3. **GPU Synchronization**: When `opt.accurate_gpu_timing` is enabled, the system synchronizes with the GPU, which provides accurate timing but may slow training
4. **Gradient Clipping**: Set by `opt.grad_clip`, helps maintain training stability but may slow convergence if set too low
5. **Learning Rate and Decay**: Control how quickly the model parameters update and how the learning rate changes over time

Sources: [train.lua:42-50](), [train.lua:61](), [train.lua:314-323]()

---

# Page: Text Generation

# Text Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sample.lua](sample.lua)

</details>



This page documents the text generation capabilities of the char-rnn system, focusing on how the trained character-level language models can be used to generate new text. For information about the training process itself, see [Training Pipeline](#2).

## Overview

The char-rnn system uses trained recurrent neural networks to generate new text one character at a time. This process uses the probabilistic language model to predict the next character based on the previously generated sequence. The text generation functionality is implemented in `sample.lua`, which loads a previously trained model checkpoint and samples characters sequentially to produce coherent text.

Sources: [sample.lua:1-10]()

## Text Generation Process

The text generation in char-rnn follows these steps:

```mermaid
flowchart TD
    A["Load Model Checkpoint"] --> B["Initialize RNN State"]
    B --> C{"Is prime text provided?"}
    C -->|"Yes"| D["Seed RNN with prime text"]
    C -->|"No"| E["Use uniform probability for first character"]
    D --> F["Begin character generation loop"]
    E --> F
    F --> G{"Sampling method?"}
    G -->|"Argmax (sample=0)"| H["Select most probable character"]
    G -->|"Probabilistic (sample=1)"| I["Sample based on probability distribution"]
    H --> J["Forward RNN with selected character"]
    I --> J
    J --> K["Update RNN state"]
    K --> L["Add character to output"]
    L --> M{"Reached length limit?"}
    M -->|"No"| F
    M -->|"Yes"| N["Return generated text"]
```

The generation loop processes one character at a time, using the current RNN state to predict the next character. At each step, the sampled character is fed back into the network to update the state for the next prediction.

Sources: [sample.lua:82-160]()

## Loading a Model

When generating text, the system first loads a model checkpoint (saved during training):

```mermaid
flowchart TD
    A["checkpoint = torch.load(model_path)"] --> B["Extract protos (model components)"]
    B --> C["Set model to evaluation mode"]
    C --> D["Extract vocabulary mapping"]
    D --> E["Create inverse vocabulary mapping"]
    E --> F["Initialize RNN state"]
```

The checkpoint contains the model architecture, parameters, and vocabulary mappings needed for generation.

Sources: [sample.lua:82-93]()

## State Initialization

Before generation begins, the RNN state must be initialized:

```mermaid
flowchart TD
    A["Create empty current_state table"] --> B["For each layer in the network"]
    B --> C["Create zero-initialized hidden state tensor"]
    C --> D{"Model type == LSTM?"}
    D -->|"Yes"| E["Add two state tensors (h and c) to current_state"]
    D -->|"No"| F["Add one state tensor (h) to current_state"]
    E & F --> G{"More layers?"}
    G -->|"Yes"| B
    G -->|"No"| H["State initialization complete"]
```

The state initialization differs slightly between LSTM and other model types. For LSTM models, each layer has both a cell state (c) and a hidden state (h), while other models only have a hidden state.

Sources: [sample.lua:95-109]()

## Seeding with Prime Text

If prime text is provided, the model processes each character to establish an initial state:

```mermaid
flowchart TD
    A["Start with empty state"] --> B["For each character in prime text"]
    B --> C["Convert character to tensor using vocabulary mapping"]
    C --> D["Forward RNN with character and current state"]
    D --> E["Extract updated state from RNN output"]
    E --> F{"More characters in prime text?"}
    F -->|"Yes"| B
    F -->|"No"| G["Seeding complete, begin sampling"]
```

This priming process allows you to influence the generation by providing an initial context.

Sources: [sample.lua:111-126]()

## Character Sampling Methods

The system offers two sampling methods controlled by the `sample` parameter:

```mermaid
flowchart TD
    A["prediction (log probabilities from RNN)"] --> B{"Sampling method"}
    B -->|"Argmax (sample=0)"| C["Find maximum probability character"]
    B -->|"Sampling (sample=1)"| D["Scale logits by temperature parameter"]
    D --> E["Convert to probabilities with softmax"]
    E --> F["Normalize probabilities to sum to 1"]
    F --> G["Sample from multinomial distribution"]
    C & G --> H["Return selected character index"]
```

The temperature parameter (when using sampling mode) affects the randomness of the output:
- Lower temperature (< 1.0): More conservative, focuses on high-probability characters
- Higher temperature (> 1.0): More diversity, but potentially less coherent text

Sources: [sample.lua:137-150]()

## Command-Line Options

The text generation process can be customized with several command-line options:

| Option | Default | Description |
|--------|---------|-------------|
| `-model` | (required) | Path to the model checkpoint file |
| `-seed` | 123 | Random number generator seed for reproducibility |
| `-sample` | 1 | Sampling method (0 = argmax, 1 = probabilistic) |
| `-primetext` | "" | Text used to "seed" the RNN state before generation |
| `-length` | 2000 | Number of characters to generate |
| `-temperature` | 1 | Controls randomness in sampling (lower = more conservative) |
| `-gpuid` | 0 | GPU to use (-1 for CPU) |
| `-opencl` | 0 | Use OpenCL instead of CUDA (1 = yes, 0 = no) |
| `-verbose` | 1 | Print diagnostics (0 = only print generated text) |

Sources: [sample.lua:20-36]()

## Generation Loop

The core text generation loop operates as follows:

```mermaid
flowchart TD
    A["Start with initial state and prediction"] --> B["For i = 1 to specified length"]
    B --> C{"Sampling method?"}
    C -->|"Argmax"| D["Select character with highest probability"]
    C -->|"Probabilistic"| E["Apply temperature scaling"]
    E --> F["Convert to probability distribution"]
    F --> G["Sample character from distribution"]
    D & G --> H["Forward RNN with selected character"]
    H --> I["Update current state"]
    I --> J["Get new prediction from RNN output"]
    J --> K["Output the selected character"]
    K --> L{"Reached length limit?"}
    L -->|"No"| B
    L -->|"Yes"| M["Generation complete"]
```

This loop continually generates characters one by one, using each prediction to inform the next, creating a coherent text stream.

Sources: [sample.lua:136-160]()

## Hardware Utilization

The system supports generation on both CPU and GPU (CUDA or OpenCL):

```mermaid
flowchart TD
    A["Check requested hardware configuration"] --> B{"GPU requested?"}
    B -->|"Yes, CUDA"| C{"CUDA libraries available?"}
    B -->|"Yes, OpenCL"| D{"OpenCL libraries available?"}
    B -->|"No"| E["Use CPU mode"]
    C -->|"Yes"| F["Set CUDA device and seed"]
    C -->|"No"| G["Fall back to CPU mode"]
    D -->|"Yes"| H["Set OpenCL device and seed"]
    D -->|"No"| I["Fall back to CPU mode"]
    F & H & E & G & I --> J["Continue with text generation"]
```

GPU acceleration can significantly speed up the generation process, especially for larger models.

Sources: [sample.lua:46-78]()

## Example Usage

To generate text using a trained model:

```bash
th sample.lua -model cv/checkpoint_10000.t7 -length 1000 -temperature 0.8 -primetext "Once upon a time"
```

This command would:
1. Load the model from `cv/checkpoint_10000.t7`
2. Seed the generation with "Once upon a time"
3. Generate 1000 characters
4. Use a temperature of 0.8 (slightly more conservative than the default)

## Integration with Training Pipeline

The text generation component fits into the overall char-rnn system as follows:

```mermaid
flowchart LR
    A["Training Pipeline"] --> B["Model Checkpoint (.t7 file)"]
    B --> C["Text Generation (sample.lua)"]
    C --> D["Generated Text Output"]
    
    E["Optional: GPU→CPU Conversion"] -.-> B
    
    subgraph "Input Configuration"
        F["Model Selection"]
        G["Sampling Parameters"]
        H["Prime Text"]
        I["Hardware Selection"]
    end
    
    F & G & H & I --> C
```

This diagram shows how the text generation module consumes the output of the training pipeline and produces new text based on the provided configuration.

Sources: [sample.lua:1-160]()

## Relationship to Model Architecture

Text generation works with any of the RNN architectures supported by char-rnn:

```mermaid
flowchart TD
    A["sample.lua"] --> B["Load model checkpoint"]
    B --> C{"Model type?"}
    C -->|"LSTM"| D["LSTM.lua architecture"]
    C -->|"GRU"| E["GRU.lua architecture"]
    C -->|"RNN"| F["RNN.lua architecture"]
    
    D & E & F --> G["Character-by-character generation"]
    G --> H["Generated text"]
```

The checkpoint contains information about which architecture was used during training, and `sample.lua` automatically uses the correct model type.

Sources: [sample.lua:82-88](), [sample.lua:96-108]()

## Performance Considerations

When generating text, several factors can affect performance:

1. **Model Size**: Larger models (more layers, more units per layer) require more computation
2. **Hardware**: GPU acceleration can significantly speed up generation
3. **Length**: Generating more characters takes proportionally more time
4. **Sampling Method**: Argmax is slightly faster than probabilistic sampling

For very long text generation, consider using a GPU if available, especially with larger models.

Sources: [sample.lua:46-78]()

---

# Page: Sampling Parameters

# Sampling Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [sample.lua](sample.lua)

</details>



This document details the parameters that control the text generation (sampling) process in the char-rnn system. These parameters affect how the trained model generates sequences of characters and directly influence the style, creativity, and determinism of the output text. For information about the training process itself, see [Training Pipeline](#2).

## Sampling Process Overview

The sampling process in char-rnn loads a trained model checkpoint and uses it to generate new text character by character. At each step, the model predicts the probability distribution for the next character, and a character is selected based on this distribution according to the sampling parameters.

```mermaid
flowchart TD
    subgraph "Sampling Process Flow"
        checkpoint["Model Checkpoint (.t7)"] -->|"Load"| model["RNN Model"]
        primeText["Optional Prime Text"] -->|"Initialize"| state["RNN State"]
        
        state -->|"Input to"| model
        model -->|"Forward pass"| probDist["Probability Distribution"]
        
        probDist -->|"Apply temperature"| scaledDist["Scaled Distribution"]
        
        sampleMode{"Sample Mode"}
        scaledDist --> sampleMode
        
        sampleMode -->|"sample=0 (Greedy)"| argmax["Select Max Probability"]
        sampleMode -->|"sample=1 (Probabilistic)"| sample["Sample from Distribution"]
        
        argmax --> nextChar["Next Character"]
        sample --> nextChar
        
        nextChar -->|"Output and feed back"| state
    end
```

Sources: [sample.lua:136-160](), [sample.lua:83-134]()

## Key Sampling Parameters

### Sample Mode

The sample mode determines whether the system selects characters deterministically or probabilistically:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `-sample` | 0 | **Greedy mode**: Always selects the character with highest probability (argmax) |
| `-sample` | 1 | **Probabilistic mode**: Samples from the probability distribution (default) |

Greedy sampling produces more predictable and "safe" text, while probabilistic sampling creates more diverse but potentially less coherent output.

```mermaid
flowchart TB
    subgraph "Sampling Mode Comparison"
        probDist["Probability Distribution<br>[0.1, 0.2, 0.6, 0.1]"]
        
        probDist --> greedy["Greedy Mode (sample=0)"]
        probDist --> prob["Probabilistic Mode (sample=1)"]
        
        greedy -->|"Always selects<br>highest probability"| greedyOut["Output: Character at index 3<br>(probability 0.6)"]
        
        prob -->|"Randomly samples based<br>on probability weights"| probOut["Possible outputs: Any character<br>with probabilities [0.1, 0.2, 0.6, 0.1]"]
    end
```

Sources: [sample.lua:140-150]()

### Temperature

Temperature is a critical parameter that controls the randomness of the sampling process:

| Parameter | Range | Effect |
|-----------|-------|--------|
| `-temperature` | (0, 1] | Divides log probabilities before applying softmax |

Lower temperature values (closer to 0, but not 0) make the model more confident and conservative in its predictions, focusing on high-probability choices. Higher values (closer to 1) make all choices more equally likely, increasing diversity but potentially reducing quality.

```mermaid
flowchart TD
    subgraph "Temperature Effect"
        logits["Raw Logits<br>[2.0, 1.0, 0.5, 0.1]"]
        
        logits -->|"temp=0.5"| lowTemp["Scaled Logits<br>[4.0, 2.0, 1.0, 0.2]"]
        logits -->|"temp=1.0"| medTemp["Scaled Logits<br>[2.0, 1.0, 0.5, 0.1]"]
        logits -->|"temp=1.5"| highTemp["Scaled Logits<br>[1.33, 0.67, 0.33, 0.07]"]
        
        lowTemp -->|"softmax"| lowProbs["Probabilities<br>[0.83, 0.12, 0.04, 0.01]"]
        medTemp -->|"softmax"| medProbs["Probabilities<br>[0.65, 0.24, 0.09, 0.02]"]
        highTemp -->|"softmax"| highProbs["Probabilities<br>[0.54, 0.28, 0.13, 0.05]"]
        
        lowProbs -->|"More peaked distribution"| peakedGen["Predictable, Repetitive Text"]
        medProbs -->|"Balanced distribution"| balancedGen["Balanced Text"]
        highProbs -->|"Flatter distribution"| flatGen["Diverse, Creative Text"]
    end
```

Sources: [sample.lua:146-147](), [Readme.md:86-87]()

### Prime Text

The prime text parameter allows you to initialize the RNN state with specific text:

| Parameter | Type | Description |
|-----------|------|-------------|
| `-primetext` | String | Text used to "seed" the RNN state before generation |

This is used to guide the model's initial state and can significantly influence the topic and style of the generated text. When no prime text is provided, the system defaults to a uniform probability distribution over the first character.

```mermaid
flowchart LR
    subgraph "Prime Text Effect"
        noPrime["No Prime Text"] -->|"Start with"| uniform["Uniform Distribution<br>over First Character"]
        uniform --> randStart["Random Starting Point"]
        
        withPrime["With Prime Text:<br>'Once upon a time'"] -->|"Process each character"| initState["Initialized RNN State"]
        initState --> contextStart["Contextual Starting Point<br>Continuation of 'Once upon a time'"]
    end
```

Sources: [sample.lua:111-134]()

### Length

The length parameter simply controls how many characters to generate:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `-length` | Integer | 2000 | Number of characters to sample |

Sources: [sample.lua:32](), [sample.lua:137-160]()

## Sampling Implementation Details

The sampling process in char-rnn involves these key steps:

1. **Model Loading**: Load the trained model checkpoint
2. **State Initialization**: Initialize the RNN state to zeros or using prime text
3. **Sampling Loop**: Generate characters one by one for the specified length
4. **Character Selection**: Select the next character based on sampling mode and temperature

```mermaid
sequenceDiagram
    participant User
    participant sample.lua as "sample.lua"
    participant rnn as "RNN Model"
    
    User->>sample.lua: Initialize with parameters
    sample.lua->>sample.lua: Load checkpoint
    sample.lua->>rnn: Initialize RNN state
    
    alt Has prime text
        sample.lua->>rnn: Process prime text to warm up state
    else No prime text
        sample.lua->>sample.lua: Start with uniform distribution
    end
    
    loop For each character in length
        sample.lua->>rnn: Forward pass with current character
        rnn->>sample.lua: Return new state and probabilities
        
        sample.lua->>sample.lua: Apply temperature scaling
        
        alt sample=0 (Greedy)
            sample.lua->>sample.lua: Select highest probability character
        else sample=1 (Probabilistic)
            sample.lua->>sample.lua: Sample from probability distribution
        end
        
        sample.lua->>User: Output character
    end
```

Sources: [sample.lua:83-160]()

## Code Implementation of Temperature Scaling

The temperature scaling is implemented in the sampling loop by dividing the log probabilities by the temperature value, which has a significant effect on the resulting probability distribution:

```lua
-- use sampling
prediction:div(opt.temperature) -- scale by temperature
local probs = torch.exp(prediction):squeeze()
probs:div(torch.sum(probs)) -- renormalize so probs sum to one
prev_char = torch.multinomial(probs:float(), 1):resize(1):float()
```

This code shows that:
1. The log probabilities are divided by the temperature
2. The exponential function converts log probabilities to raw probabilities
3. The probabilities are renormalized to sum to 1
4. A character is sampled based on these adjusted probabilities

Sources: [sample.lua:145-149]()

## Practical Usage Guidelines

### Temperature Selection Guide

| Task | Recommended Temperature | Expected Result |
|------|------------------------|-----------------|
| Conservative/accurate text | 0.2 - 0.5 | Text closely resembling training corpus, less creative |
| Balanced generation | 0.7 - 0.9 | Good balance between coherence and creativity |
| Creative/diverse text | 1.0 | Maximum diversity, potentially less coherent |

### Sample Mode Selection

| Goal | Recommended Sample Mode | Rationale |
|------|------------------------|-----------|
| Deterministic output | 0 (Greedy) | Always choose most likely character |
| Creative output | 1 (Probabilistic) | Allow for diversity in generated text |

### Example Commands

Generate conservative, focused text:
```
th sample.lua cv/checkpoint.t7 -temperature 0.4 -gpuid -1
```

Generate creative text with context:
```
th sample.lua cv/checkpoint.t7 -temperature 1.0 -primetext "The meaning of life is" -length 1000 -gpuid -1
```

Sources: [Readme.md:77-88](), [sample.lua:21-36]()

## Parameter Interaction with Model Complexity

The effects of sampling parameters can vary based on model complexity. Larger models (higher `rnn_size` and more layers) may be more sensitive to temperature variations:

```mermaid
flowchart TD
    subgraph "Parameter Interaction"
        model["Model Complexity<br>(rnn_size, num_layers)"] --- sampParam["Sampling Parameters<br>(temperature, sample mode)"]
        
        model -->|"Higher complexity"| sensTemp["More sensitive to<br>temperature changes"]
        model -->|"Lower complexity"| robustTemp["Less sensitive to<br>temperature changes"]
        
        sampParam -->|"Low temperature"| deterOut["Deterministic Output"]
        sampParam -->|"High temperature"| randOut["Random Output"]
        
        sensTemp & deterOut --> precise["Precise, Coherent Text"]
        sensTemp & randOut --> creative["Creative but Potentially Incoherent"]
        robustTemp & deterOut --> limited["Limited Vocabulary/Patterns"]
        robustTemp & randOut --> unpredictable["Unpredictable Quality"]
    end
```

Sources: [Readme.md:108-126]()

## Troubleshooting Sampling Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Repetitive text loops | Temperature too low | Increase temperature |
| Incoherent text | Temperature too high | Decrease temperature |
| Unexpected output | Mismatch between training and sampling GPU/CPU settings | Use same hardware type for training and sampling or convert checkpoint |
| Characters missing from output | Character not in training vocabulary | Ensure all needed characters are in training data |

Sources: [sample.lua:46-78](), [Readme.md:90-96]()

---

# Page: Model Architectures

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/GRU.lua](model/GRU.lua)
- [model/LSTM.lua](model/LSTM.lua)
- [model/RNN.lua](model/RNN.lua)

</details>



This page provides a technical overview of the recurrent neural network (RNN) architectures implemented in the char-rnn system. The system supports three distinct RNN variants: Long Short-Term Memory (LSTM), Gated Recurrent Unit (GRU), and the basic RNN. Each architecture can be selected for character-level language modeling tasks with different trade-offs in computational complexity, memory requirements, and performance.

For information about how these architectures are used in the training process, see [Training Pipeline](#2). For details on text generation with these models, see [Text Generation](#3).

## Common Architecture Design

All three architectures share a similar design pattern and interface within the char-rnn framework:

```mermaid
graph TD
    subgraph "Network Architecture Pattern"
        input["Input Character<br/>(One-Hot Encoded)"] --> layer1["Layer 1"]
        layer1 --> layer2["Layer 2<br/>(if n>=2)"]
        layer2 --> dots["..."]
        dots --> layerN["Layer n"]
        layerN --> proj["Linear Projection<br/>(rnn_size → input_size)"]
        proj --> logsoft["LogSoftMax<br/>(Character Probabilities)"]
        
        dropout["Dropout<br/>(Between Layers)"] -.-> layer1
        dropout -.-> layer2
        dropout -.-> layerN
    end
```

### Shared Interface Parameters

Each architecture module (`LSTM.lua`, `GRU.lua`, and `RNN.lua`) exports a function that takes the same parameters:

| Parameter | Description |
|-----------|-------------|
| `input_size` | Size of input vocabulary (number of unique characters) |
| `rnn_size` | Size of the hidden state in the recurrent units |
| `n` | Number of layers in the network |
| `dropout` | Dropout probability (0 means no dropout) |

### Common Implementation Features

All architecture implementations share these characteristics:

1. **Multi-layer support**: Each implementation can stack multiple identical cells
2. **One-hot encoding**: First layer converts input characters to one-hot vectors
3. **Dropout regularization**: Optional dropout between layers (but not applied to input)
4. **Final projection**: Top hidden state is projected back to vocabulary size
5. **Log-softmax output**: Final output is log probabilities for the next character
6. **Torch module**: Each returns a network as a `nn.gModule` with identical interfaces

Sources: [model/LSTM.lua:3-62](). [model/GRU.lua:8-61](). [model/RNN.lua:3-42]().

## LSTM Architecture

The LSTM (Long Short-Term Memory) is the most sophisticated RNN variant in the system, designed to capture long-range dependencies in text.

### LSTM Cell Structure

```mermaid
graph TD
    subgraph "LSTM Cell Implementation"
        x["x (Input)"] --> i2h["i2h Linear<br/>(input_size → 4*rnn_size)"]
        prev_h["prev_h"] --> h2h["h2h Linear<br/>(rnn_size → 4*rnn_size)"]
        
        i2h --> all_input_sums["all_input_sums<br/>(i2h + h2h)"]
        h2h --> all_input_sums
        
        all_input_sums --> split["Split into 4 Parts"]
        
        split --> n1["n1"]
        split --> n2["n2"]
        split --> n3["n3"]
        split --> n4["n4"]
        
        n1 --> in_gate["in_gate<br/>(Sigmoid)"]
        n2 --> forget_gate["forget_gate<br/>(Sigmoid)"]
        n3 --> out_gate["out_gate<br/>(Sigmoid)"]
        n4 --> in_transform["in_transform<br/>(Tanh)"]
        
        in_gate --> mul1["×"]
        in_transform --> mul1
        
        forget_gate --> mul2["×"]
        prev_c["prev_c"] --> mul2
        
        mul1 --> add["+"]
        mul2 --> add
        
        add --> next_c["next_c"]
        next_c --> tanh_c["Tanh"]
        
        tanh_c --> mul3["×"]
        out_gate --> mul3
        
        mul3 --> next_h["next_h"]
    end
```

### Implementation Details

The LSTM implementation is found in [model/LSTM.lua]() and uses:

1. **State representation**: Each LSTM layer maintains two states:
   - Cell state (`prev_c`): Long-term memory storage
   - Hidden state (`prev_h`): Current output of the cell

2. **Gate mechanism**: LSTM uses three gates to control information flow:
   - Input gate: Controls what new information to add to cell state
   - Forget gate: Controls what information to remove from cell state 
   - Output gate: Controls what from cell state to output

3. **Implementation flow**:
   - Combined linear transformation for efficiency ([LSTM.lua:30-32]())
   - Gates computed using sigmoid activations ([LSTM.lua:37-39]())
   - Cell state update through gating mechanism ([LSTM.lua:43-46]())
   - Output generation using output gate ([LSTM.lua:48]())

4. **Layer stacking**: When stacking multiple layers, the output `next_h` of layer L-1 becomes the input to layer L, optionally with dropout applied.

Sources: [model/LSTM.lua:3-62]().

## GRU Architecture

The GRU (Gated Recurrent Unit) is a simplified RNN architecture that achieves performance similar to LSTM with fewer parameters.

### GRU Cell Structure

```mermaid
graph TD
    subgraph "GRU Cell Implementation"
        x["x (Input)"] --> update_gate_in["Linear for update gate"]
        x --> reset_gate_in["Linear for reset gate"]
        x --> p1["p1 Linear<br/>(input_size → rnn_size)"]
        
        prev_h["prev_h"] --> update_gate_h["Linear for update gate"]
        prev_h --> reset_gate_h["Linear for reset gate"]
        
        update_gate_in --> update_sum["+"]
        update_gate_h --> update_sum
        
        reset_gate_in --> reset_sum["+"]
        reset_gate_h --> reset_sum
        
        update_sum --> update_gate["update_gate<br/>(Sigmoid)"]
        reset_sum --> reset_gate["reset_gate<br/>(Sigmoid)"]
        
        reset_gate --> mul1["×"]
        prev_h --> mul1
        
        mul1 --> gated_hidden["gated_hidden"]
        gated_hidden --> p2["p2 Linear<br/>(rnn_size → rnn_size)"]
        
        p1 --> add1["+"]
        p2 --> add1
        
        add1 --> hidden_candidate["hidden_candidate<br/>(Tanh)"]
        
        update_gate --> mul2["×"]
        hidden_candidate --> mul2
        
        update_gate --> inv["1 - update_gate"]
        inv --> mul3["×"]
        prev_h --> mul3
        
        mul2 --> next_h["+"]
        mul3 --> next_h
    end
```

### Implementation Details

The GRU implementation is found in [model/GRU.lua]() and is based on the paper referenced in the code comments ([GRU.lua:6]()).

1. **State representation**: GRU maintains only a hidden state (`prev_h`), combining the concepts of cell and hidden state.

2. **Gate mechanism**: GRU uses two gates:
   - Update gate (`update_gate`): Controls how much of the previous state to keep
   - Reset gate (`reset_gate`): Controls how much of the previous state to forget when computing new candidate

3. **Implementation flow**:
   - Helper function `new_input_sum` for gate computations ([GRU.lua:17-21]())
   - Compute update and reset gates ([GRU.lua:39-40]())
   - Apply reset gate to previous hidden state ([GRU.lua:42]())
   - Compute candidate hidden state ([GRU.lua:45]())
   - Blend previous and candidate states using update gate ([GRU.lua:47-49]())

4. **Efficient update**: The update gate creates an interpolation between the previous hidden state and the candidate hidden state, eliminating the need for a separate cell state.

Sources: [model/GRU.lua:4-63]().

## RNN Architecture

The basic RNN is the simplest recurrent architecture, using a direct transformation of input and previous state to compute the next state.

### RNN Cell Structure

```mermaid
graph TD
    subgraph "Basic RNN Cell Implementation"
        x["x (Input)"] --> i2h["i2h Linear<br/>(input_size → rnn_size)"]
        prev_h["prev_h"] --> h2h["h2h Linear<br/>(rnn_size → rnn_size)"]
        
        i2h --> add["+"]
        h2h --> add
        
        add --> tanh["Tanh"]
        
        tanh --> next_h["next_h"]
    end
```

### Implementation Details

The basic RNN implementation is found in [model/RNN.lua]() and is the most straightforward:

1. **State representation**: RNN maintains a single hidden state (`prev_h`).

2. **Hidden state update**:
   - Linear transformation of input (`i2h`) ([RNN.lua:28]())
   - Linear transformation of previous hidden state (`h2h`) ([RNN.lua:29]())
   - Addition of both transformations
   - Application of tanh activation function ([RNN.lua:30]())

3. **Simplicity**: The RNN lacks gating mechanisms to control information flow, making it simpler but more prone to training difficulties with long sequences.

Sources: [model/RNN.lua:3-44]().

## Architecture Comparison

### Technical Comparison

| Architecture | Parameters Per Layer | States | Gates | Vanishing Gradient Resistance |
|--------------|---------------------|--------|-------|-------------------------------|
| LSTM | 4 × rnn_size × (input_size + rnn_size + 1) | Cell state, Hidden state | Input, Forget, Output | High |
| GRU | 3 × rnn_size × (input_size + rnn_size + 1) | Hidden state | Update, Reset | Medium-High |
| RNN | rnn_size × (input_size + rnn_size + 1) | Hidden state | None | Low |

### Memory and Computational Requirements

```mermaid
graph LR
    subgraph "Resource Requirements"
        lstm["LSTM"]
        gru["GRU"]
        rnn["RNN"]
        
        subgraph "Memory"
            lstm_mem["High"]
            gru_mem["Medium"]
            rnn_mem["Low"]
        end
        
        subgraph "Computation"
            lstm_comp["High"]
            gru_comp["Medium"]
            rnn_comp["Low"]
        end
        
        lstm --> lstm_mem
        lstm --> lstm_comp
        gru --> gru_mem
        gru --> gru_comp
        rnn --> rnn_mem
        rnn --> rnn_comp
    end
```

### Selection Guidelines

- **LSTM**: Best for capturing long-term dependencies in text. Use when training on long sequences where relationships between distant characters matter (like structured text with matching parentheses or quotes).

- **GRU**: Good balance between performance and efficiency. Use when computational resources are constrained but still need good modeling of medium-range dependencies.

- **RNN**: Fastest to train and run but limited in capturing long dependencies. Use for simple character-level models where only very short-range dependencies matter, or for educational purposes to understand the challenges of basic RNNs.

Sources: [model/LSTM.lua](), [model/GRU.lua](), [model/RNN.lua]().

## Implementation Note

All three model architectures ultimately return a `nn.gModule` with identical input/output interfaces, making them interchangeable in the training and sampling pipelines. The model selection is done at initialization time through command-line parameters.

Sources: [model/LSTM.lua:61](), [model/GRU.lua:60](), [model/RNN.lua:41]().

---

# Page: LSTM Implementation

# LSTM Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/LSTM.lua](model/LSTM.lua)

</details>



## Purpose and Scope

This document describes the Long Short-Term Memory (LSTM) implementation in the char-rnn system. It covers the LSTM architecture, its implementation details in the codebase, and how the various components work together to process sequential character data. The LSTM is one of three RNN architectures available in the system (for information about the other architectures, see [GRU Implementation](#4.2) and [RNN Implementation](#4.3)).

## LSTM Architecture Overview

The LSTM (Long Short-Term Memory) architecture is designed to address the vanishing gradient problem that traditional RNNs face when learning long-term dependencies. It does this through specialized gates that control information flow and a cell state that serves as a memory mechanism.

```mermaid
graph LR
    subgraph "LSTM Cell"
        x["Input (x)"] --> i2h["Input Transform"]
        prev_h["Previous h"] --> h2h["Hidden Transform"]
        
        i2h --> add["Sum"]
        h2h --> add
        
        add --> split["Split into 4 parts"]
        
        split --> ig["Input Gate<br>(sigmoid)"]
        split --> fg["Forget Gate<br>(sigmoid)"]
        split --> og["Output Gate<br>(sigmoid)"]
        split --> in_t["Input Transform<br>(tanh)"]
        
        prev_c["Previous c"] --> mul_f["×"]
        fg --> mul_f
        
        in_t --> mul_i["×"]
        ig --> mul_i
        
        mul_f --> add_c["+ (next_c)"]
        mul_i --> add_c
        
        add_c --> next_c["Next Cell State (c)"]
        add_c --> tanh_c["tanh"]
        
        tanh_c --> mul_o["×"]
        og --> mul_o
        
        mul_o --> next_h["Next Hidden State (h)"]
    end
```

Sources: [model/LSTM.lua:33-48]()

## Implementation in char-rnn

The LSTM implementation in char-rnn is defined in the `model/LSTM.lua` file. The implementation uses Torch's neural network modules to create an LSTM network with configurable parameters.

### Core Function

The main function `LSTM.lstm` takes four parameters:
- `input_size`: Size of the vocabulary (number of possible characters)
- `rnn_size`: Dimension of the hidden state vectors
- `n`: Number of LSTM layers
- `dropout`: Dropout probability (optional, defaults to 0)

```mermaid
graph TD
    subgraph "LSTM.lstm Function Workflow"
        init["Initialize inputs table"] --> loop["Loop through n layers"]
        loop --> build_lstm["Build LSTM cells"]
        build_lstm --> gates["Create gates<br>- Input gate<br>- Forget gate<br>- Output gate<br>- Input transform"]
        gates --> lstm_ops["Perform LSTM operations<br>- Cell state update<br>- Hidden state update"]
        lstm_ops --> collect["Collect outputs"]
        collect --> decoder["Add decoder layer<br>(projection + softmax)"]
        decoder --> return["Return nn.gModule"]
    end
```

Sources: [model/LSTM.lua:3-62]()

### Input and Output Structure

The LSTM module is implemented as a Torch `gModule` with a carefully structured set of inputs and outputs:

#### Inputs:
1. The input character (converted to one-hot encoding)
2. Previous cell states for each layer
3. Previous hidden states for each layer

#### Outputs:
1. Cell states for each layer
2. Hidden states for each layer
3. Final logits after projection through decoder layer

The total number of inputs is `2*n+1`, where `n` is the number of LSTM layers.

Sources: [model/LSTM.lua:6-12]()

### Multi-Layer LSTM Network Architecture

The implementation supports multiple stacked LSTM layers, where the output of one layer feeds into the next. The final output is projected to vocabulary size and passed through a log-softmax layer.

```mermaid
graph TD
    subgraph "Multi-Layer LSTM Network"
        input["Input Character"] --> onehot["OneHot Encoding"]
        
        subgraph "Layer 1"
            onehot --> lstm1["LSTM Cell"]
            prev_c1["prev_c[1]"] --> lstm1
            prev_h1["prev_h[1]"] --> lstm1
            lstm1 --> next_c1["next_c[1]"]
            lstm1 --> next_h1["next_h[1]"]
        end
        
        subgraph "Layer 2"
            next_h1 --> drop1["Dropout (optional)"]
            drop1 --> lstm2["LSTM Cell"]
            prev_c2["prev_c[2]"] --> lstm2
            prev_h2["prev_h[2]"] --> lstm2
            lstm2 --> next_c2["next_c[2]"]
            lstm2 --> next_h2["next_h[2]"]
        end
        
        next_h2 --> dots["..."]
        
        subgraph "Layer n"
            dots --> dropn["Dropout (optional)"]
            dropn --> lstmn["LSTM Cell"]
            prev_cn["prev_c[n]"] --> lstmn
            prev_hn["prev_h[n]"] --> lstmn
            lstmn --> next_cn["next_c[n]"]
            lstmn --> next_hn["next_h[n]"]
        end
        
        next_hn --> top_drop["Final Dropout (optional)"]
        top_drop --> proj["Linear Projection"]
        proj --> logsoft["LogSoftMax"]
        logsoft --> output["Output Probabilities"]
    end
```

Sources: [model/LSTM.lua:14-59]()

### LSTM Cell Implementation Details

Each LSTM cell in the implementation consists of the following components:

#### 1. Linear Transformations
The input `x` and previous hidden state `prev_h` undergo separate linear transformations:
- `i2h`: Input-to-hidden transformation (`input_size_L` → `4 * rnn_size`)
- `h2h`: Hidden-to-hidden transformation (`rnn_size` → `4 * rnn_size`)

These are added together to form `all_input_sums`.

#### 2. Gate Computations
The combined input is reshaped and split into four components:
- Input gate: Controls how much new information to add to cell state
- Forget gate: Controls how much of the previous cell state to retain
- Output gate: Controls how much of the cell state to expose as output
- Input transform: Transforms the input for addition to cell state

#### 3. Cell State Update
The cell state is updated using the formula:
```
next_c = (forget_gate * prev_c) + (in_gate * in_transform)
```

#### 4. Hidden State Computation
The hidden state is computed as:
```
next_h = out_gate * tanh(next_c)
```

Sources: [model/LSTM.lua:30-48]()

### First Layer Special Case

The first LSTM layer handles input differently from subsequent layers:
- It receives the raw input character converted to one-hot encoding
- The input size is the vocabulary size (`input_size`)

```
if L == 1 then 
  x = OneHot(input_size)(inputs[1])
  input_size_L = input_size
else 
  x = outputs[(L-1)*2] 
  if dropout > 0 then x = nn.Dropout(dropout)(x) end
  input_size_L = rnn_size
end
```

Sources: [model/LSTM.lua:21-28]()

### Output Decoder

After processing through all LSTM layers, the final hidden state is transformed into character probabilities:
1. Optional dropout is applied to the final hidden state
2. A linear projection transforms from `rnn_size` to `input_size` (vocabulary size)
3. LogSoftMax is applied to convert to log probabilities

```
local top_h = outputs[#outputs]
if dropout > 0 then top_h = nn.Dropout(dropout)(top_h) end
local proj = nn.Linear(rnn_size, input_size)(top_h):annotate{name='decoder'}
local logsoft = nn.LogSoftMax()(proj)
```

Sources: [model/LSTM.lua:54-59]()

## Parameter Management

The LSTM implementation relies on the Torch neural network modules, which automatically handle parameter initialization. The weights for the linear transformations and other parameters are part of the resulting model.

| Parameter | Description | Default |
|-----------|-------------|---------|
| input_size | Size of vocabulary (number of possible characters) | Required |
| rnn_size | Dimension of hidden state vectors | Required |
| n | Number of LSTM layers | Required |
| dropout | Dropout probability between layers | 0 |

Sources: [model/LSTM.lua:3-4]()

## Integration with the Overall System

The LSTM module is integrated into the char-rnn system as one of three available RNN architectures. It is used by the training and sampling pipelines when specified as the model type.

```mermaid
graph TD
    subgraph "System Architecture"
        train["train.lua"] --> model_selection{"Model Selection"}
        model_selection -->|"lstm"| lstm_model["LSTM.lua"]
        model_selection -->|"gru"| gru_model["GRU.lua"]
        model_selection -->|"rnn"| rnn_model["RNN.lua"]
        
        lstm_model --> model["Neural Network Model"]
        gru_model --> model
        rnn_model --> model
        
        model --> train_loop["Training Loop"]
        model --> sample["sample.lua"]
        
        train_loop --> ckpt["Checkpoint"]
        ckpt --> sample
    end
```

The LSTM implementation offers the most sophisticated recurrent architecture in the char-rnn system, providing better capability to model long-term dependencies in text compared to the basic RNN.

Sources: [model/LSTM.lua:1-64]()

---

# Page: GRU Implementation

# GRU Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/GRU.lua](model/GRU.lua)

</details>



This document details the Gated Recurrent Unit (GRU) implementation used within the char-rnn character-level language model. For information about other model architectures, see [LSTM Implementation](#4.1) or [RNN Implementation](#4.3). This page focuses specifically on the GRU architecture, its components, and how it's implemented in the codebase.

## GRU Overview

The Gated Recurrent Unit (GRU) is a type of recurrent neural network architecture that was introduced as a simpler alternative to LSTMs. GRUs use gating mechanisms to control information flow but with fewer parameters than LSTMs, making them potentially faster to train while still capturing long-term dependencies in sequence data.

In the char-rnn system, GRU serves as one of three available recurrent architectures that can be selected at training time.

Sources: [model/GRU.lua:4-7]()

## GRU Architecture

### Conceptual Design

The GRU cell consists of two main gates that control information flow and memory:

1. **Update Gate (z)**: Controls how much of the previous hidden state should be kept
2. **Reset Gate (r)**: Controls how much of the previous hidden state should influence the new candidate

Unlike LSTM, GRU doesn't maintain a separate cell state and uses gating mechanisms to update its single hidden state directly.

```mermaid
graph LR
    subgraph "GRU Cell"
        X["Input x(t)"] --> UG["Update Gate (z)"]
        X --> RG["Reset Gate (r)"]
        X --> HC["Hidden Candidate"]
        
        H_prev["Previous Hidden State h(t-1)"] --> UG
        H_prev --> RG
        
        RG --> |"r*h(t-1)"| HC
        H_prev --> |"via reset gate"| HC
        
        HC --> |"h'(t)"| HS["Hidden State Update"]
        UG --> |"z"| HS
        H_prev --> |"1-z"| HS
        
        HS --> H_next["Next Hidden State h(t)"]
    end
```

**Diagram: GRU Cell Architecture**

Sources: [model/GRU.lua:38-49]()

### Mathematical Formulation

The GRU operates according to the following equations:

1. Update gate: $z_t = \sigma(W_{xz}x_t + W_{hz}h_{t-1} + b_z)$
2. Reset gate: $r_t = \sigma(W_{xr}x_t + W_{hr}h_{t-1} + b_r)$
3. Candidate hidden state: $\tilde{h}_t = \tanh(W_{xh}x_t + W_{hh}(r_t \odot h_{t-1}) + b_h)$
4. Final hidden state: $h_t = z_t \odot \tilde{h}_t + (1-z_t) \odot h_{t-1}$

Where:
- $x_t$ is the input at time t
- $h_{t-1}$ is the previous hidden state
- $\sigma$ is the sigmoid function
- $\odot$ represents element-wise multiplication

Sources: [model/GRU.lua:38-49]()

## Implementation Details

The GRU implementation in char-rnn is found in `model/GRU.lua`. The main function `GRU.gru()` creates a GRU network with configurable parameters.

### Function Parameters

```
GRU.gru(input_size, rnn_size, n, dropout)
```

| Parameter | Description |
|-----------|-------------|
| `input_size` | Size of the input (vocabulary size) |
| `rnn_size` | Size of the hidden state |
| `n` | Number of layers in the GRU network |
| `dropout` | Dropout probability (default 0) |

Sources: [model/GRU.lua:8-9]()

### Implementation Structure

```mermaid
flowchart TD
    subgraph "GRU.gru Function"
        Init["Initialize inputs array"] --> LayerLoop["For each layer L"]
        LayerLoop --> |"L=1?"| FirstLayer["Process first layer<br>with OneHot encoding"]
        LayerLoop --> |"L>1?"| OtherLayer["Process other layers<br>with optional dropout"]
        
        FirstLayer & OtherLayer --> Gates["Compute gates:<br>update_gate, reset_gate"]
        Gates --> Candidate["Compute hidden_candidate"]
        Candidate --> NewState["Compute next_h state"]
        NewState --> Outputs["Add to outputs array"]
        
        LayerLoop --> Decoder["Set up decoder"]
        Decoder --> Final["Return nn.gModule"]
    end
```

**Diagram: GRU Implementation Flow**

Sources: [model/GRU.lua:11-60]()

### GRU Cell Implementation

The core GRU cell implements the computation described in the mathematical formulation above. It is constructed using Torch's neural network modules:

```mermaid
graph TD
    subgraph "GRU Cell Implementation"
        x["Input x"] --> i2h1["i2h (Linear)"]
        x --> i2h2["i2h (Linear)"]
        x --> p1["p1 (Linear)"]
        
        prev_h["Previous h"] --> h2h1["h2h (Linear)"]
        prev_h --> h2h2["h2h (Linear)"]
        
        i2h1 --> sum1["sum (CAddTable)"]
        h2h1 --> sum1
        sum1 --> update_gate["update_gate (Sigmoid)"]
        
        i2h2 --> sum2["sum (CAddTable)"]
        h2h2 --> sum2
        sum2 --> reset_gate["reset_gate (Sigmoid)"]
        
        reset_gate --> gated_h["gated_hidden (CMulTable)"]
        prev_h --> gated_h
        
        gated_h --> p2["p2 (Linear)"]
        p1 --> add["add (CAddTable)"]
        p2 --> add
        add --> hidden_candidate["hidden_candidate (Tanh)"]
        
        update_gate --> zh["zh (CMulTable)"]
        hidden_candidate --> zh
        
        update_gate --> inv["1-z (AddConstant, MulConstant)"]
        inv --> zhm1["zhm1 (CMulTable)"]
        prev_h --> zhm1
        
        zh --> next_h["next_h (CAddTable)"]
        zhm1 --> next_h
    end
```

**Diagram: GRU Cell Code Structure**

Sources: [model/GRU.lua:38-49]()

### Key Implementation Components

1. **Gate Computation** (lines 38-40): Both update and reset gates use the `new_input_sum` helper function to compute linear projections from both input and previous hidden state, followed by sigmoid activation.

2. **Helper Function** (lines 17-21): The `new_input_sum` function creates the common pattern of:
   - Linear projection from input to hidden size
   - Linear projection from previous hidden state to hidden size
   - Addition of these two projections

3. **Hidden Candidate Computation** (lines 42-45):
   - Multiplication of reset gate with previous hidden state
   - Linear projections of input and gated hidden state
   - Addition followed by tanh activation

4. **Hidden State Update** (lines 47-49):
   - Weighted combination of candidate hidden state and previous hidden state
   - Weights determined by update gate value

5. **Output Projection** (lines 54-58):
   - Final output layer with optional dropout
   - Linear projection to vocabulary size
   - LogSoftMax to produce character probabilities

Sources: [model/GRU.lua:17-58]()

## Multi-layer GRU Structure

The implementation supports stacking multiple GRU layers for deeper networks:

```mermaid
graph TD
    X["Input x"] --> OneHot["OneHot Encoding"]
    OneHot --> GRU1["GRU Layer 1"]
    GRU1 --> |"optional dropout"| GRU2["GRU Layer 2"]
    GRU2 --> |"..."| GRUN["GRU Layer N"]
    GRUN --> |"optional dropout"| Proj["Linear Projection"]
    Proj --> LogSoft["LogSoftMax"]
    LogSoft --> Output["Output Probabilities"]
```

**Diagram: Multi-layer GRU Network**

Sources: [model/GRU.lua:25-58]()

## Integration with char-rnn System

The GRU model is one of three model types that can be selected in the training pipeline:

```mermaid
graph LR
    Train["train.lua"] --> |"model_type='gru'"| CreateModel["Create GRU model"]
    CreateModel --> RunTraining["Run training loop"]
    
    Sample["sample.lua"] --> |"Load model"| CheckModel["Check model type"]
    CheckModel --> |"is GRU"| UseGRU["Use GRU for generation"]
    UseGRU --> GenerateText["Generate text"]
```

**Diagram: GRU in System Context**

Sources: [model/GRU.lua:2-62]()

## Implementation Highlights

1. **Torch Neural Network Components**: The implementation uses Torch's `nn` library components like `Linear`, `Sigmoid`, `Tanh`, `CAddTable`, and `CMulTable` to construct the computational graph.

2. **Layer Handling**: The implementation supports multiple stacked GRU layers with proper information flow between them.

3. **Input Processing**: The first layer applies one-hot encoding to the input, while subsequent layers take output from previous layers.

4. **Dropout Support**: Optional dropout can be applied between layers for regularization.

5. **Character Prediction**: The final layer projects to vocabulary size and applies LogSoftMax for predicting the next character.

Sources: [model/GRU.lua:2-62]()

## Comparison with Other Architectures

Compared to the other RNN variants in the codebase:

- **vs. LSTM**: GRU uses fewer parameters as it has only two gates (update and reset) instead of LSTM's three gates (input, forget, output) and doesn't maintain a separate cell state.

- **vs. Basic RNN**: GRU adds gating mechanisms to help with the vanishing gradient problem, making it better at capturing long-term dependencies than basic RNNs.

For more detailed information on the other model architectures, see [LSTM Implementation](#4.1) or [RNN Implementation](#4.3).

---

# Page: RNN Implementation

# RNN Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/RNN.lua](model/RNN.lua)

</details>



This document provides a detailed explanation of the basic Recurrent Neural Network (RNN) implementation in the char-rnn system. The basic RNN serves as the simplest option among the three available recurrent architectures in the system, with the other two being LSTM and GRU. For information about those more complex architectures, see [LSTM Implementation](#4.1) and [GRU Implementation](#4.2).

## RNN Architecture Overview

The basic RNN implementation in this codebase follows the standard recurrent neural network design, which is simpler than LSTM and GRU variants. It processes sequential data by maintaining a hidden state that gets updated at each time step.

```mermaid
flowchart LR
    subgraph "Basic RNN Cell"
        direction LR
        x["Input (x)"] --> i2h["i2h Linear"]
        prev_h["Previous h"] --> h2h["h2h Linear"]
        
        i2h --> add(("Add"))
        h2h --> add
        add --> tanh["tanh()"]
        tanh --> next_h["Next Hidden State (h)"]
    end
```

Sources: [model/RNN.lua:27-30]()

## Implementation Details

The RNN implementation is contained in the `model/RNN.lua` file, which defines a function `RNN.rnn()` that constructs the network architecture using Torch's Neural Network modules.

### Function Signature

```
RNN.rnn(input_size, rnn_size, n, dropout)
```

Parameters:
- `input_size`: Size of the character vocabulary
- `rnn_size`: Size of the hidden state in the RNN
- `n`: Number of layers in the RNN
- `dropout`: Dropout probability for regularization (applied between layers)

Sources: [model/RNN.lua:3]()

### Network Construction

The RNN uses Torch's nn.gModule to define a computational graph. The construction process has these main steps:

1. Creating input placeholders
2. Building recurrent layers
3. Adding an output decoder

```mermaid
flowchart TD
    subgraph "RNN Network Construction"
        direction TB
        inputs["Create Inputs<br>- Input x<br>- Previous hidden states"] --> 
        layers["Build Layers<br>(for each layer L)"] -->
        decoder["Add Output Decoder<br>- Linear projection<br>- LogSoftMax"]
        
        subgraph "Layer Construction Loop"
            direction LR
            getInput["Get inputs<br>(x or prev layer output)"] -->
            applyDropout["Apply dropout<br>(if not first layer)"] -->
            createCell["Create RNN Cell<br>- i2h Linear<br>- h2h Linear<br>- Add & tanh"] -->
            storeOutput["Store layer output"]
        end
        
        layers --> |"for each layer"| getInput
    end
```

Sources: [model/RNN.lua:5-41]()

### Input Processing

For the first layer, the input is processed through a OneHot encoding layer to convert character indices to one-hot vectors:

```mermaid
flowchart LR
    x["Input x<br>(character index)"] --> oneHot["OneHot(input_size)"] 
    oneHot --> encoded["One-hot encoded vector"]
```

For subsequent layers, the input comes from the previous layer's output, with optional dropout applied:

```mermaid
flowchart LR
    prevOutput["Previous layer output"] --> dropout{"Dropout > 0?"}
    dropout -->|"Yes"| applyDropout["nn.Dropout(dropout)"] --> nextInput["Input to next layer"]
    dropout -->|"No"| nextInput
```

Sources: [model/RNN.lua:17-25]()

### RNN Cell Structure

The core RNN cell implements the fundamental recurrent operation:

```mermaid
flowchart LR
    x["Input (x)"] --> i2h["i2h = nn.Linear(input_size_L, rnn_size)"]
    prev_h["Previous hidden state"] --> h2h["h2h = nn.Linear(rnn_size, rnn_size)"]
    
    i2h --> caddtable["nn.CAddTable()"]
    h2h --> caddtable
    caddtable --> tanh["nn.Tanh()"]
    tanh --> next_h["next_h (output)"]
```

This implements the basic RNN update equation:
h_t = tanh(W_ih * x_t + W_hh * h_{t-1})

Sources: [model/RNN.lua:27-30]()

### Multi-layer Architecture

The implementation supports stacking multiple RNN layers, where each layer processes the output of the previous layer:

```mermaid
flowchart TD
    input["Input x"] --> rnn1["RNN Layer 1"]
    rnn1 --> dropout1{"Dropout"}
    dropout1 --> rnn2["RNN Layer 2"]
    rnn2 --> dropout2{"Dropout"}
    dropout2 --> rnn3["RNN Layer n"]
    rnn3 --> final["Final Hidden State"]
    
    h1_prev["Previous h1"] --> rnn1
    h2_prev["Previous h2"] --> rnn2
    hn_prev["Previous hn"] --> rnn3
    
    rnn1 --> h1_next["Next h1"]
    rnn2 --> h2_next["Next h2"]
    rnn3 --> hn_next["Next hn"]
```

Sources: [model/RNN.lua:15-33]()

### Output Decoder

After processing through all RNN layers, the final hidden state is passed through a decoder to generate probabilities for the next character:

```mermaid
flowchart LR
    top_h["Top hidden state"] --> dropout{"Dropout > 0?"}
    dropout -->|"Yes"| applyDropout["nn.Dropout(dropout)"] --> proj["nn.Linear(rnn_size, input_size)"]
    dropout -->|"No"| proj
    proj --> logsoft["nn.LogSoftMax()"]
    logsoft --> output["Output probabilities"]
```

Sources: [model/RNN.lua:34-39]()

## Complete RNN Network Structure

The following diagram shows the complete structure of a 2-layer RNN as implemented in the codebase:

```mermaid
flowchart TD
    input["Input (character index)"] --> onehot["OneHot(input_size)"]
    onehot --> i2h1["i2h_L1 = Linear(input_size, rnn_size)"]
    
    prev_h1["Previous h_1"] --> h2h1["h2h_L1 = Linear(rnn_size, rnn_size)"]
    
    i2h1 --> add1(("Add"))
    h2h1 --> add1
    add1 --> tanh1["tanh()"]
    tanh1 --> h1["h_1"]
    
    h1 --> dropout1{"dropout > 0?"}
    dropout1 -->|"Yes"| do1["Dropout(dropout)"] --> i2h2["i2h_L2 = Linear(rnn_size, rnn_size)"]
    dropout1 -->|"No"| i2h2
    
    prev_h2["Previous h_2"] --> h2h2["h2h_L2 = Linear(rnn_size, rnn_size)"]
    
    i2h2 --> add2(("Add"))
    h2h2 --> add2
    add2 --> tanh2["tanh()"]
    tanh2 --> h2["h_2"]
    
    h2 --> dropoutTop{"dropout > 0?"}
    dropoutTop -->|"Yes"| doTop["Dropout(dropout)"] --> proj["Linear(rnn_size, input_size)"]
    dropoutTop -->|"No"| proj
    
    proj --> logsoft["LogSoftMax()"]
    logsoft --> output["Output probabilities"]
    
    h1 --> h1_out["Next h_1"]
    h2 --> h2_out["Next h_2"]
```

Sources: [model/RNN.lua:3-42]()

## Integration with the Char-RNN System

The RNN implementation is one of three model architectures available in the char-rnn system. It's selected when the `model` command-line option is set to `rnn`.

```mermaid
flowchart LR
    modelSelection{"model parameter"} --> |"rnn"| rnnModel["RNN.rnn()"]
    modelSelection --> |"lstm"| lstmModel["LSTM.lstm()"]
    modelSelection --> |"gru"| gruModel["GRU.gru()"]
    
    rnnModel & lstmModel & gruModel --> train["Training loop"]
    train --> |"checkpoint"| sample["Sampling process"]
```

## Comparison with Other Architectures

The basic RNN is the simplest recurrent architecture in the system and has these characteristics compared to LSTM and GRU:

| Feature | Basic RNN | LSTM | GRU |
|---------|----------|------|-----|
| Cell complexity | Simple | Complex | Moderate |
| Parameter count | Lowest | Highest | Moderate |
| Memory capacity | Limited | Strong | Good |
| Vanishing gradient | Vulnerable | Resistant | Resistant |
| Computational cost | Lowest | Highest | Moderate |

Basic RNN limitations: 
- Cannot effectively capture long-term dependencies due to the vanishing gradient problem
- Often performs worse than LSTM and GRU on complex sequences
- May struggle with learning longer patterns in text

Advantages:
- Simple to understand and implement
- Computationally efficient
- Fewer parameters to train
- May be sufficient for simple character patterns or small datasets

Sources: [model/RNN.lua:1-44]()

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/tinyshakespeare/input.txt](data/tinyshakespeare/input.txt)
- [util/CharSplitLMMinibatchLoader.lua](util/CharSplitLMMinibatchLoader.lua)

</details>



This document explains how the char-rnn system processes text data for training character-level language models. It covers the text preprocessing pipeline, vocabulary creation, tensor conversion, and batch management systems used by the training and sampling components.

## Overview

The char-rnn data processing system is responsible for converting raw text into the numerical format required for training recurrent neural networks. This process includes reading input text files, building character vocabularies, converting characters to numerical tensors, and organizing data into batches.

The system is implemented primarily through the `CharSplitLMMinibatchLoader` class, which provides an interface for accessing training, validation, and test data in properly formatted batches.

```mermaid
flowchart TD
    subgraph "Data Processing Overview"
        direction TB
        inputText["Input Text File"] --> dataLoader["CharSplitLMMinibatchLoader"]
        dataLoader --> vocabMap["Vocabulary Mapping"]
        dataLoader --> dataTensor["Data Tensor"]
        dataLoader --> batchManager["Batch Management"]
        
        batchManager --> trainData["Training Batches"]
        batchManager --> valData["Validation Batches"] 
        batchManager --> testData["Test Batches"]
        
        trainData & valData & testData --> modelTraining["Training Loop"]
    end
```

Sources: [util/CharSplitLMMinibatchLoader.lua:1-179]()

## CharSplitLMMinibatchLoader Class

The `CharSplitLMMinibatchLoader` class is the central component responsible for handling all data processing needs. It transforms text into a format suitable for training RNNs and provides easy access to batches.

### Key Responsibilities

- Loading and preprocessing text data
- Creating character-to-index vocabulary mappings
- Converting text to numerical tensors
- Managing data batches with specified sequence lengths
- Splitting data into training, validation, and test sets
- Providing optimized access to data batches

### Creation and Initialization

The loader is initialized with parameters specifying:
- Data directory: Location of the input text file
- Batch size: Number of sequences in each batch
- Sequence length: Number of characters in each sequence
- Split fractions: Proportions of data used for train/val/test

```mermaid
classDiagram
    class CharSplitLMMinibatchLoader {
        +batch_size
        +seq_length
        +vocab_size
        +vocab_mapping
        +x_batches
        +y_batches
        +split_sizes
        +batch_ix
        +ntrain, nval, ntest
        +create(data_dir, batch_size, seq_length, split_fractions)
        +reset_batch_pointer(split_index, batch_index)
        +next_batch(split_index)
        +text_to_tensor(in_textfile, out_vocabfile, out_tensorfile)
    }
```

Sources: [util/CharSplitLMMinibatchLoader.lua:5-99]()

## Data Preprocessing Pipeline

The data preprocessing pipeline involves several key steps that transform raw text into the tensor format required for training the RNN model.

```mermaid
flowchart TB
    inputText["input.txt"] --> checkFiles{"Check for<br/>preprocessed files"}
    
    checkFiles -->|"Missing/stale"| preprocess["text_to_tensor()"]
    checkFiles -->|"Up to date"| loadCached["Load cached files"]
    
    preprocess --> createVocab["Create character vocabulary"]
    createVocab --> convertToTensor["Convert text to tensor"]
    convertToTensor --> saveFiles["Save vocab.t7 and data.t7"]
    saveFiles --> loadCached
    
    loadCached --> reshape["Reshape data into batches"]
    reshape --> splitData["Split into train/val/test"]
    
    splitData --> resetPointers["Initialize batch pointers"]
    resetPointers --> dataLoaderObj["CharSplitLMMinibatchLoader object"]
```

Sources: [util/CharSplitLMMinibatchLoader.lua:8-99](), [util/CharSplitLMMinibatchLoader.lua:125-177]()

### File Handling and Caching

The loader first checks if preprocessed files already exist:
- `vocab.t7`: Contains character-to-index mapping
- `data.t7`: Contains the tensor representation of the input text

If these files exist and are up-to-date (not older than the input text file), they're loaded directly. Otherwise, the system runs the preprocessing steps to create them.

Sources: [util/CharSplitLMMinibatchLoader.lua:14-39]()

### Vocabulary Creation

The vocabulary creation process:
1. Reads the input text in chunks
2. Identifies all unique characters in the text
3. Assigns a unique numerical index to each character
4. Stores this mapping in the `vocab_mapping` table

```mermaid
flowchart LR
    subgraph "Vocabulary Creation"
        inputText["Raw Text"] --> uniqueChars["Identify Unique Characters"]
        uniqueChars --> indexAssignment["Assign Index to Each Character"]
        indexAssignment --> vocabMap["vocab_mapping Dictionary"]
    end
```

Sources: [util/CharSplitLMMinibatchLoader.lua:136-156]()

### Text to Tensor Conversion

Once the vocabulary mapping is created, the system converts the text into a tensor:

1. Creates a ByteTensor of the same length as the input text
2. Iterates through the text, replacing each character with its vocabulary index
3. Saves the resulting tensor to `data.t7`

This conversion is performed by the static `text_to_tensor` method.

Sources: [util/CharSplitLMMinibatchLoader.lua:157-177]()

## Batch Management

After converting text to a tensor, the system organizes the data into batches suitable for training.

### Data Reshaping

The loader reshapes the data into a 2D representation:
1. Views the data as a matrix of `batch_size × (seq_length * nbatches)`
2. Splits this into chunks of sequence length
3. Creates corresponding target tensors (shifted by one character)

```mermaid
flowchart TD
    subgraph "Tensor to Batches"
        dataTensor["1D Data Tensor"] --> reshape["Reshape to batch_size × sequences"]
        reshape --> splitSequences["Split into sequence chunks"]
        splitSequences --> createXY["Create x_batches and y_batches"]
        
        note["y_batches = x_batches shifted by 1 <br/>(next character prediction)"]
    end
```

Sources: [util/CharSplitLMMinibatchLoader.lua:61-70]()

### Train/Validation/Test Splits

The data is divided into training, validation, and test sets based on the specified split fractions:

```
┌───────────────────────────────────────────────────────────┐
│                      All Batches                           │
├────────────────────┬────────────┬─────────────────────────┤
│     Training       │ Validation │         Test            │
│     (ntrain)       │   (nval)   │        (ntest)          │
└────────────────────┴────────────┴─────────────────────────┘
```

Sources: [util/CharSplitLMMinibatchLoader.lua:77-91]()

### Batch Access Methods

The loader provides methods to access batches:

- `reset_batch_pointer(split_index, batch_index)`: Resets the pointer for a specific data split
- `next_batch(split_index)`: Returns the next batch for a given split (train/val/test)

These methods handle the logistics of cycling through batches and ensuring proper offsets between different data splits.

Sources: [util/CharSplitLMMinibatchLoader.lua:101-123]()

## Implementation Details

### Character-Level Processing

The system processes text at the character level rather than word level:
- Each unique character in the text is assigned an index
- This includes letters, numbers, punctuation, whitespace, etc.
- No tokenization or word-level processing is performed

This granular representation allows the model to learn patterns at the character level, including word formation, punctuation usage, and spacing.

Sources: [util/CharSplitLMMinibatchLoader.lua:136-156]()

### Data Structure

The key data structures maintained by the loader:

| Structure | Description |
|-----------|-------------|
| `vocab_mapping` | Dictionary mapping characters to numerical indices |
| `x_batches` | Tensor of input batches (each of size batch_size × seq_length) |
| `y_batches` | Tensor of target batches (x shifted by one character) |
| `batch_ix` | Array of current batch indices for each split |
| `split_sizes` | Array containing number of batches in each split |

Sources: [util/CharSplitLMMinibatchLoader.lua:11-70]()

### Batch Preparation Logic

The batch preparation process involves several key steps:

```mermaid
flowchart LR
    subgraph "Batch Preparation"
        data["Raw Tensor"] --> ydata["Create y_data (shifted version)"]
        data --> reshape["Reshape to batch_size × (seq_length * nbatches)"]
        ydata --> reshapeY["Reshape y_data similarly"]
        reshape --> splitX["Split into x_batches"]
        reshapeY --> splitY["Split into y_batches"]
    end
```

The system prepares both input batches (`x_batches`) and corresponding target batches (`y_batches`). The target batches are shifted by one character, as the model's task is to predict the next character in the sequence.

Sources: [util/CharSplitLMMinibatchLoader.lua:60-70]()

## Usage in Training

The data loader is used by the training pipeline to:
1. Load and preprocess the input text
2. Create vocabulary mappings
3. Provide batches of data during training iterations
4. Cycle through training, validation, and test data as needed

The loader's interface abstracts away the complexities of data management, allowing the training code to focus on model optimization.

Sources: [util/CharSplitLMMinibatchLoader.lua:106-123]()

---

# Page: Checkpoint Management

# Checkpoint Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [convert_gpu_cpu_checkpoint.lua](convert_gpu_cpu_checkpoint.lua)
- [inspect_checkpoint.lua](inspect_checkpoint.lua)

</details>



## Overview

This document details the checkpoint management system in char-rnn, which handles how model checkpoints are saved, loaded, inspected, and converted. Checkpoints are essential for preserving training progress, enabling text generation from trained models, and transferring models between computing environments (GPU/CPU).

The checkpoint system interfaces directly with both the [Training Pipeline](#2) and [Text Generation](#3) components of char-rnn.

Sources: [Readme.md:69-72](), [Readme.md:77-84](), [Readme.md:90-96]()

## Checkpoint File Structure

Checkpoints in char-rnn are stored as Torch serialized files (`.t7` format) that contain three primary components:

1. **Neural network models** (`protos`): The trained neural network components
2. **Configuration options** (`opt`): Settings used during training
3. **Validation losses** (`val_losses`): History of validation performance

```mermaid
flowchart TD
    subgraph "Checkpoint File (.t7)"
        direction TB
        protos["protos: Neural Network Models"]
        opt["opt: Training Configuration"]
        val_losses["val_losses: Validation History"]
    end

    subgraph "Components of protos"
        direction TB
        rnn["RNN/LSTM/GRU Model"]
        encoder["One-Hot Encoder"]
        criterion["Training Criterion"]
    end

    protos --> rnn
    protos --> encoder
    protos --> criterion
```

Sources: [inspect_checkpoint.lua:37-42](), [convert_gpu_cpu_checkpoint.lua:61-62]()

## Checkpoint Creation and Naming

During training, checkpoints are automatically saved to the `cv` directory. The frequency of checkpoint creation is controlled by the `eval_val_every` parameter in the training configuration.

### Checkpoint Naming Convention

Checkpoint filenames follow this convention:
`lm_[model-type]_epoch[epoch-number]_[validation-loss].t7`

For example:
`lm_lstm_epoch0.95_2.0681.t7`

This filename indicates:
- Model type: LSTM
- Training progress: Epoch 0.95 (95% through the first epoch)
- Validation loss: 2.0681

The validation loss value is particularly important as it indicates model quality - lower values generally represent better models.

```mermaid
flowchart LR
    subgraph "Training Process"
        direction TB
        train["Training Loop"]
        eval["Validation Evaluation"]
        save["Save Checkpoint"]
    end

    subgraph "Checkpoint Lifecycle"
        direction TB
        checkpoints["cv/lm_lstm_epoch0.95_2.0681.t7"]
        inspect["Inspect Checkpoint"]
        convert["Convert GPU→CPU"]
        sample["Sample Text"]
        converted["cv/lm_lstm_epoch0.95_2.0681.t7_cpu.t7"]
    end

    train --> |"Every eval_val_every iterations"| eval
    eval --> |"Save progress"| save
    save --> checkpoints
    
    checkpoints --> inspect
    checkpoints --> convert
    checkpoints --> |"GPU sampling"| sample
    convert --> converted
    converted --> |"CPU sampling"| sample
```

Sources: [Readme.md:69-72]()

## Checkpoint Management Tools

The char-rnn system provides two specialized tools for working with checkpoints:

### 1. Inspecting Checkpoints

The `inspect_checkpoint.lua` script allows you to examine the contents of a checkpoint without loading it for training or sampling:

```
th inspect_checkpoint.lua -model cv/lm_lstm_epoch30.00_1.3950.t7 -gpuid -1
```

This displays:
- The training configuration options (`opt`)
- The validation loss history (`val_losses`)

This information helps you understand how the model was trained and select the best checkpoint for text generation.

Sources: [inspect_checkpoint.lua:1-43]()

### 2. Converting GPU Checkpoints to CPU

The `convert_gpu_cpu_checkpoint.lua` script converts checkpoints trained on GPU to a format compatible with CPU:

```
th convert_gpu_cpu_checkpoint.lua cv/lm_lstm_epoch30.00_1.3950.t7
```

This creates a new checkpoint file named `cv/lm_lstm_epoch30.00_1.3950.t7_cpu.t7` that can be used for text generation on systems without GPU support.

```mermaid
flowchart TD
    subgraph "GPU → CPU Conversion Process"
        load["Load Checkpoint\ncheckpoint = torch.load(model)"]
        convert["Convert to CPU\nprotos[k]:double()"]
        save["Save as New File\nmodel_cpu.t7"]
    end
    
    orig["GPU Checkpoint\n(.t7)"] --> load
    load --> convert
    convert --> save
    save --> cpu["CPU Checkpoint\n(.t7_cpu.t7)"]
    
    subgraph "Usage"
        gpu_sample["GPU Sampling\nth sample.lua model.t7"]
        cpu_sample["CPU Sampling\nth sample.lua model_cpu.t7 -gpuid -1"]
    end
    
    orig --> gpu_sample
    cpu --> cpu_sample
```

Sources: [convert_gpu_cpu_checkpoint.lua:1-74](), [Readme.md:90-96]()

## Best Practices for Checkpoint Management

### Selecting the Best Checkpoint

While it might be tempting to use the final checkpoint from training, the best model is typically the one with the lowest validation loss. These are not always the same due to potential overfitting.

1. Run `inspect_checkpoint.lua` on multiple checkpoints to identify the one with the lowest validation loss
2. Use that checkpoint for text generation

### GPU and CPU Compatibility

To ensure smooth workflow between different computing environments:

1. If training on GPU but needing to generate text on CPU:
   - Convert your checkpoint using `convert_gpu_cpu_checkpoint.lua`
   - Use the resulting CPU checkpoint with `sample.lua -gpuid -1`

2. Always maintain consistency between training and sampling environments:
   - GPU checkpoint → GPU sampling
   - CPU checkpoint → CPU sampling

Sources: [Readme.md:120-126](), [Readme.md:90-96]()

## Relationship to Training and Sampling Workflows

```mermaid
sequenceDiagram
    participant train as "train.lua"
    participant cv as "Checkpoint Files"
    participant convert as "convert_gpu_cpu_checkpoint.lua"
    participant inspect as "inspect_checkpoint.lua"
    participant sample as "sample.lua"
    
    train->>cv: Save model checkpoint<br/>(every eval_val_every iterations)
    Note over cv: lm_lstm_epoch[N]_[loss].t7
    
    alt Checkpoint inspection
        inspect->>cv: Request checkpoint
        cv->>inspect: Return model configuration<br/>and validation losses
    end
    
    alt GPU to CPU conversion
        convert->>cv: Request GPU checkpoint
        cv->>convert: Return checkpoint data
        convert->>cv: Save CPU version<br/>(with _cpu.t7 suffix)
    end
    
    alt Text generation
        sample->>cv: Load best checkpoint<br/>(lowest validation loss)
        cv->>sample: Return model
        sample->>sample: Generate text
    end
```

Sources: [Readme.md:69-72](), [Readme.md:77-84](), [Readme.md:90-96]()

## Command-Line Options for Checkpoint Tools

### inspect_checkpoint.lua Options

| Option    | Description                | Default |
|-----------|----------------------------|---------|
| `-model`  | Path to checkpoint file    | (required) |
| `-gpuid`  | GPU ID to use (-1 for CPU) | 0       |
| `-opencl` | Use OpenCL instead of CUDA | 0       |

### convert_gpu_cpu_checkpoint.lua Options

| Option    | Description                | Default |
|-----------|----------------------------|---------|
| `-model`  | GPU checkpoint to convert  | (required) |
| `-gpuid`  | GPU ID to use              | 0       |
| `-opencl` | Use OpenCL instead of CUDA | 0       |

Sources: [inspect_checkpoint.lua:10-18](), [convert_gpu_cpu_checkpoint.lua:17-25]()

## Summary

Checkpoint management is a critical aspect of working with char-rnn models. Proper understanding of checkpoint naming, selection, and conversion ensures optimal results when generating text from trained models and enables efficient workflow across different computing environments.

The checkpoint system bridges the gap between the training and sampling phases of char-rnn, allowing users to preserve training progress, evaluate model quality, and deploy models in various environments.

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util/OneHot.lua](util/OneHot.lua)
- [util/misc.lua](util/misc.lua)
- [util/model_utils.lua](util/model_utils.lua)

</details>



This page documents the utility functions and modules used throughout the char-rnn system. These utilities serve as foundational components that support the core functionality of training and sampling from recurrent neural networks.

For information about how these utilities are used in the training process, see [Training Pipeline](#2). For details on parameter management specifics, see [Parameter Management](#7.1). For more information on one-hot encoding implementation, see [One-Hot Encoding](#7.2).

## Overview of Utility Modules

The char-rnn repository includes three main utility modules:

1. **model_utils.lua** - Provides functions for neural network parameter management and model cloning
2. **OneHot.lua** - Implements one-hot encoding for character input processing
3. **misc.lua** - Contains miscellaneous helper functions

```mermaid
graph TD
    subgraph "Utility Modules"
        ModelUtils["model_utils.lua"]
        OneHot["OneHot.lua"]
        Misc["misc.lua"]
    end
    
    subgraph "Core System Components"
        Train["train.lua"]
        Sample["sample.lua"]
        RNNModels["RNN/LSTM/GRU Models"]
    end
    
    ModelUtils -->|"Parameter management<br>Network cloning"| Train
    ModelUtils -->|"Network cloning"| Sample
    OneHot -->|"Character encoding"| Train
    OneHot -->|"Character encoding"| Sample
    Misc -->|"Helper functions"| Train
    Misc -->|"Helper functions"| RNNModels
```

Sources: [util/model_utils.lua](), [util/OneHot.lua](), [util/misc.lua]()

## Model Parameter Management

The `model_utils.lua` file contains two primary functions that are critical for RNN implementation:

### combine_all_parameters

This function takes multiple network modules and combines all their parameters into a single flat parameter vector, which is essential for optimization algorithms that operate on all parameters at once.

```mermaid
flowchart TD
    A["Input: Multiple network modules"] --> B["Extract parameters and gradParameters"]
    B --> C["Identify unique storage locations"]
    C --> D["Create flat parameter vector"]
    D --> E["Remap tensors to sections of flat vector"]
    E --> F["Handle shared parameters"]
    F --> G["Output: flatParameters, flatGradParameters"]
```

Sources: [util/model_utils.lua:9-108]()

### clone_many_times

This function creates multiple clones of a network module with shared parameters but separate states. This is essential for implementing recurrent neural networks unrolled through time.

```mermaid
flowchart TD
    A["Input: Network (net) and timesteps (T)"] --> B["Serialize network to memory"]
    B --> C["Create T clones by deserializing"]
    C --> D["Ensure parameter sharing across clones"]
    D --> E["Output: Array of network clones"]
```

Sources: [util/model_utils.lua:113-160]()

## One-Hot Encoding

The `OneHot` module in `OneHot.lua` provides character-to-vector conversion functionality, implemented as a Torch neural network module.

### Module Structure and Operation

```mermaid
classDiagram
    class "nn.Module" {
        +forward()
        +backward()
    }
    
    class "OneHot" {
        -outputSize: int
        -_eye: Tensor
        +__init(outputSize)
        +updateOutput(input)
    }
    
    "nn.Module" <|-- "OneHot"
```

The module works by:
1. Initializing with vocabulary size (`outputSize`)
2. Creating and caching an identity matrix of size `outputSize`
3. Converting input indices to the long data type
4. Using index selection from the identity matrix to efficiently create one-hot vectors

```mermaid
flowchart LR
    A["Character indices<br>(e.g., [5, 10, 3])"] --> B["OneHot Module"]
    B --> C["One-hot vectors<br>(size: batch × vocabSize)"]
    
    subgraph "Implementation Details"
        D["Identity matrix<br>(size: vocabSize × vocabSize)"]
        E["Index selection<br>output:copy(eye:index(1, longInput))"]
    end
    
    B --> D
    D --> E
    E --> C
```

Sources: [util/OneHot.lua:2-20]()

## Miscellaneous Utilities

The `misc.lua` file contains the utility function `clone_list`, which is used for tensor management.

### clone_list

This function creates a clone of a list of tensors and optionally zeros them.

```mermaid
flowchart TD
    A["Input: List of tensors<br>Optional zero_too flag"] --> B["Create new list"]
    B --> C["Clone each tensor in original list"]
    C --> D{"zero_too is true?"}
    D -->|"Yes"| E["Zero all cloned tensors"]
    D -->|"No"| F["Skip zeroing"]
    E --> G["Output: List of cloned tensors"]
    F --> G
```

This is particularly useful for managing state tensors in recurrent networks between time steps.

Sources: [util/misc.lua:4-13]()

## Integration with Core System Components

The utility functions integrate with the core components of char-rnn in the following ways:

```mermaid
graph TD
    subgraph "Training (train.lua)"
        T_Init["Initialize model"]
        T_Unroll["Unroll through time"]
        T_Forward["Forward pass"]
        T_Backward["Backward pass"]
        T_Optim["Optimization step"]
    end
    
    subgraph "Sampling (sample.lua)"
        S_Init["Load model"]
        S_Forward["Forward step"]
        S_Sample["Sample character"]
        S_Update["Update state"]
    end
    
    subgraph "Utility Functions"
        MU_Clone["model_utils.clone_many_times"]
        MU_Combine["model_utils.combine_all_parameters"]
        OH["OneHot.updateOutput"]
        CL["misc.clone_list"]
    end
    
    T_Init -->|"Uses"| MU_Combine
    T_Unroll -->|"Uses"| MU_Clone
    T_Forward -->|"Uses"| OH
    T_Backward -->|"Uses indirectly"| MU_Combine
    
    S_Init -->|"May use"| MU_Clone
    S_Forward -->|"Uses"| OH
    S_Update -->|"May use"| CL
    
    T_Init -->|"Creates"| T_Unroll
    T_Unroll -->|"Enables"| T_Forward
    T_Forward -->|"Feeds into"| T_Backward
    T_Backward -->|"Updates via"| T_Optim
    
    S_Init -->|"Prepares"| S_Forward
    S_Forward -->|"Produces logits for"| S_Sample
    S_Sample -->|"Triggers"| S_Update
    S_Update -->|"Feeds back to"| S_Forward
```

Sources: [util/model_utils.lua](), [util/OneHot.lua](), [util/misc.lua]()

## Key Implementation Details

### Parameter Handling in model_utils.lua

The parameter flattening process in `combine_all_parameters` is particularly sophisticated:

1. It identifies all unique storage locations to avoid duplication
2. It handles shared parameters correctly by tracking storage pointers
3. It creates a contiguous parameter space for efficient optimization
4. It maintains the correct mapping between the flat parameter vector and the original network parameters

### Efficient One-Hot Encoding

The `OneHot` module implements one-hot encoding efficiently by:

1. Caching an identity matrix to avoid reconstruction on each call
2. Using Torch's indexing functionality instead of explicit loops
3. Handling batches of indices in a single operation

These utility functions may appear simple, but they handle complex operations that are essential for the proper functioning of the char-rnn system, particularly for training deep recurrent neural networks unrolled through time.

---

# Page: Parameter Management

# Parameter Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util/model_utils.lua](util/model_utils.lua)

</details>



## Purpose and Scope

This document explains the parameter management utilities in the char-rnn system, specifically focusing on how model parameters are combined, flattened, and cloned. These utilities are essential for efficiently training recurrent neural networks by managing parameter sharing across time steps and optimizing how parameters are organized for the optimization algorithms. This page does not cover the optimization process itself or the specific model architectures; for those topics, see [Training Loop](#2.2) and [Model Architectures](#4).

## Overview

The char-rnn system's parameter management is primarily handled by the `model_utils.lua` module, which provides two key functions:

1. `combine_all_parameters`: Combines parameters from multiple networks into a single flat tensor
2. `clone_many_times`: Creates multiple copies of a network that share the same underlying parameters

These utilities address two fundamental requirements in RNN implementations:
- The need to manage parameters across unrolled time steps
- The efficient organization of parameters for gradient-based optimization

```mermaid
graph TD
    subgraph "Parameter Management Utilities"
        combine["combine_all_parameters()"]
        clone["clone_many_times()"]
    end
    
    subgraph "Training Process"
        modelDef["Model Definition"]
        unroll["Temporal Unrolling"]
        optim["Optimization"]
    end
    
    modelDef --> clone
    clone --> unroll
    unroll --> combine
    combine --> optim
```

Sources: [util/model_utils.lua:9-108](), [util/model_utils.lua:113-160]()

## Parameter Combination

### Purpose and Function

The `combine_all_parameters` function serves a critical role in the optimization process by:

1. Taking multiple neural network modules as input
2. Extracting all their parameters and gradient parameters
3. Flattening them into a single contiguous tensor
4. Handling complex cases where parameters might be shared between modules

This is particularly important for optimizers that expect a single parameter vector for efficient updates.

```mermaid
graph TD
    subgraph "combine_all_parameters Function"
        input["Multiple Network Modules"] --> extract["Extract Parameters"]
        extract --> detect["Detect Shared Storage"]
        detect --> flatten["Flatten Parameters"]
        flatten --> output["Single Parameter Vector"]
    end
    
    style input fill:#f9f9f9
    style output fill:#f9f9f9
```

Sources: [util/model_utils.lua:9-108]()

### Implementation Details

The parameter combination process works in multiple steps:

1. **Parameter Collection**: The function first collects all parameters and gradient parameters from the input networks [util/model_utils.lua:12-27]()

2. **Storage Tracking**: It identifies unique storage instances to handle parameter sharing correctly [util/model_utils.lua:29-36]()

3. **Parameter Flattening**: The core flattening logic creates a single tensor that preserves the relationships between shared parameters [util/model_utils.lua:40-100]()

4. **Result**: Returns both flattened parameters and flattened gradient parameters [util/model_utils.lua:103-107]()

```mermaid
graph LR
    subgraph "Parameter Collection Process"
        n1["Network 1"] --> p1["Parameters"]
        n1 --> g1["Grad Parameters"]
        n2["Network 2"] --> p2["Parameters"]
        n2 --> g2["Grad Parameters"]
        
        p1 --> flatP["Flat Parameters"]
        p2 --> flatP
        g1 --> flatG["Flat Grad Parameters"]
        g2 --> flatG
    end
```

Sources: [util/model_utils.lua:9-108]()

### Technical Details on Flattening

The flattening process handles a complex case: parameters that share the same underlying storage. This is important because:

1. In neural networks, parameters are sometimes views of the same underlying data
2. Naive flattening would duplicate these shared parameters
3. The `flatten` inner function addresses this by:
   - Identifying unique storage instances
   - Creating a flat tensor with the correct total size
   - Maintaining the relationships between parameters that share storage

This approach ensures that when the optimizer updates the flattened parameters, those updates are correctly reflected in all the original network modules.

Sources: [util/model_utils.lua:38-100]()

## Model Cloning

### Purpose and Function

The `clone_many_times` function addresses a fundamental requirement in RNN implementation: creating multiple copies of a network that share the same underlying parameters. This is essential for:

1. **Temporal Unrolling**: RNNs process sequences by being unrolled over time
2. **Parameter Sharing**: All time steps need to share the same parameters
3. **Memory Efficiency**: Avoiding redundant parameter storage

```mermaid
graph LR
    original["Original Network"] --> clone1["Clone 1"]
    original --> clone2["Clone 2"] 
    original --> cloneN["Clone T"]
    
    subgraph "Parameter Sharing"
        p1["Parameters"] --- clone1
        p1 --- clone2
        p1 --- cloneN
    end
```

Sources: [util/model_utils.lua:113-160]()

### Implementation Details

The cloning process involves several key steps:

1. **Serialization**: The original network is serialized to a memory buffer [util/model_utils.lua:129-130]()

2. **Multiple Deserialization**: For each clone, the network is deserialized from the buffer, creating a new structure [util/model_utils.lua:132-137]()

3. **Parameter Sharing**: The parameters of each clone are set to point to the parameters of the original network [util/model_utils.lua:139-151]()

4. **Return Value**: A table containing all the clones is returned [util/model_utils.lua:154-159]()

This approach ensures that:
- Each clone has an independent network structure
- All clones share the same parameter tensors
- When gradients update the parameters during training, all clones see the updated values

```mermaid
sequenceDiagram
    participant O as "Original Network"
    participant M as "Memory Buffer"
    participant C1 as "Clone 1"
    participant C2 as "Clone 2"
    
    O->>M: Serialize network structure
    M->>C1: Deserialize to create Clone 1
    M->>C2: Deserialize to create Clone 2
    O->>C1: Share parameters and gradients
    O->>C2: Share parameters and gradients
```

Sources: [util/model_utils.lua:113-160]()

### Technical Considerations

The cloning implementation has several important technical aspects:

1. **Memory Management**: Each deserialization creates a new reader to avoid pointer issues [util/model_utils.lua:135-136]()

2. **Parameter Types**: The function handles both regular parameters and "parametersNoGrad" (parameters that don't receive gradient updates) [util/model_utils.lua:124-150]()

3. **Garbage Collection**: Explicit garbage collection is performed after each clone to manage memory usage [util/model_utils.lua:155]()

Sources: [util/model_utils.lua:113-160]()

## Integration with Training Process

The parameter management utilities are integral to the char-rnn training pipeline. Here's how they're utilized:

```mermaid
graph TD
    subgraph "Model Initialization"
        createModel["Create RNN/LSTM/GRU Model"]
        protos["Network Prototypes"]
    end
    
    subgraph "Temporal Unrolling"
        cloneModels["Clone Models T Times"]
        unrolledNets["Unrolled Networks"]
    end
    
    subgraph "Parameter Management"
        combineParams["Combine All Parameters"]
        flatParams["Flat Parameter Vector"]
    end
    
    subgraph "Optimization"
        optimizer["Optimizer"]
        updateParams["Parameter Updates"]
    end
    
    createModel --> protos
    protos --> cloneModels
    cloneModels --> unrolledNets
    unrolledNets --> combineParams
    combineParams --> flatParams
    flatParams --> optimizer
    optimizer --> updateParams
    updateParams --> flatParams
```

When training an RNN:

1. A prototype network is created based on the selected architecture (LSTM, GRU, or basic RNN)
2. `clone_many_times` creates T copies for sequence processing (where T is the sequence length)
3. `combine_all_parameters` flattens all parameters for the optimizer
4. During backpropagation, gradients flow through the unrolled network
5. The optimizer updates the flat parameter vector
6. Changes automatically propagate to all network clones due to parameter sharing

This approach allows efficient backpropagation through time while maintaining a cohesive parameter set across all time steps.

Sources: [util/model_utils.lua:9-108](), [util/model_utils.lua:113-160]()

## Relationship to Sampling Process

During text generation (sampling), parameter management is also important:

1. The trained model is loaded from a checkpoint
2. The network is cloned for each step of the generation process
3. Parameter sharing ensures consistent behavior across generation steps

This maintains the recurrent state while iteratively generating each character in the output text.

```mermaid
graph LR
    subgraph "Sampling Process"
        loadModel["Load Model"]
        cloneForSampling["Clone for Sampling"]
        genChar["Generate Character"]
        updateState["Update RNN State"]
    end
    
    loadModel --> cloneForSampling
    cloneForSampling --> genChar
    genChar --> updateState
    updateState -->|"Next step"| genChar
```

Sources: [util/model_utils.lua:113-160]()

## Summary

The parameter management utilities in char-rnn provide essential functionality for effective RNN training and text generation:

- `combine_all_parameters` efficiently organizes parameters for optimization
- `clone_many_times` enables parameter sharing across unrolled time steps
- Together, they allow the system to handle sequences of arbitrary length while maintaining parameter coherence

These utilities address the fundamental challenges of training recurrent neural networks by managing the complex relationship between network structure, parameter sharing, and optimization requirements.

Sources: [util/model_utils.lua:9-108](), [util/model_utils.lua:113-160]()

---

# Page: One-Hot Encoding

# One-Hot Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util/OneHot.lua](util/OneHot.lua)

</details>



This document explains the one-hot encoding implementation used in the char-rnn system. One-hot encoding is a critical preprocessing step that converts categorical character data into numerical vectors suitable for neural network processing. The implementation is contained in the `OneHot` module, which is used in both the training and sampling pipelines.

## What is One-Hot Encoding?

One-hot encoding is a representation technique where each character in the vocabulary is transformed into a binary vector. This vector has the length equal to the vocabulary size, with all values set to 0 except for a single 1 at the position corresponding to the character's index in the vocabulary.

```mermaid
graph LR
    subgraph "One-Hot Encoding Process"
        direction LR
        char["Character Index<br/>e.g., 3"] --> oneHot["One-Hot Vector<br/>[0,0,1,0,0,...,0]"]
    end
```

Sources: [util/OneHot.lua:1-21]()

## Implementation in char-rnn

The `OneHot` module is implemented as a Torch neural network module that extends `nn.Module`, allowing it to be integrated seamlessly into the neural network architecture.

```mermaid
classDiagram
    class "nn.Module" {
        +updateOutput()
        +updateGradInput()
        +accGradParameters()
    }
    class "OneHot" {
        -outputSize: number
        -_eye: torch.Tensor
        +__init(outputSize)
        +updateOutput(input)
    }
    "nn.Module" <|-- "OneHot"
```

Sources: [util/OneHot.lua:1-2]()

### Module Constructor

The `OneHot` module is initialized with an `outputSize` parameter, which represents the size of the vocabulary (total number of unique characters):

```
function OneHot:__init(outputSize)
  parent.__init(self)
  self.outputSize = outputSize
  self._eye = torch.eye(outputSize)
end
```

The constructor caches an identity matrix of size `outputSize`. This matrix is used as a lookup table where each row represents the one-hot encoding for a specific character index.

Sources: [util/OneHot.lua:4-11]()

### Update Output Implementation

The core functionality is in the `updateOutput` method, which transforms the input indices into one-hot vectors:

```
function OneHot:updateOutput(input)
  self.output:resize(input:size(1), self.outputSize):zero()
  if self._eye == nil then self._eye = torch.eye(self.outputSize) end
  self._eye = self._eye:float()
  local longInput = input:long()
  self.output:copy(self._eye:index(1, longInput))
  return self.output
end
```

This method:
1. Resizes the output tensor to match the batch size (`input:size(1)`) and the vocabulary size
2. Ensures the identity matrix exists and is in the correct format (float)
3. Converts the input tensor to long integers for indexing
4. Uses tensor indexing operations to efficiently copy the appropriate rows from the identity matrix

Sources: [util/OneHot.lua:13-20]()

## Data Flow and Integration

The `OneHot` module is a critical component in the data processing pipeline of char-rnn. It sits between the character indexing and the neural network model.

```mermaid
flowchart LR
    subgraph "Character to Network Input Conversion"
        direction LR
        rawText["Raw Text<br/>Characters"] --> charToIdx["Character to Index<br/>Mapping"] 
        charToIdx --> indices["Character Indices<br/>Tensor"]
        indices --> oneHotModule["OneHot Module"] 
        oneHotModule --> oneHotVectors["One-Hot Vectors<br/>Tensor"]
        oneHotVectors --> rnnInput["RNN Input"]
    end
```

Sources: [util/OneHot.lua:1-21]()

## Memory Optimization

One-hot encoding can be memory-intensive for large vocabularies. The char-rnn implementation includes a key optimization to improve performance:

1. **Identity Matrix Caching**: Instead of creating new one-hot vectors for each batch, the implementation caches an identity matrix where each row represents a one-hot vector.

2. **Efficient Indexing**: The implementation uses Torch's `index` operation to efficiently select rows from the identity matrix corresponding to the input indices.

```mermaid
graph TD
    subgraph "One-Hot Encoding Optimization"
        direction TB
        eye["Identity Matrix<br/>Cache<br/>(self._eye)"] --> indexOp["index(1, longInput)<br/>Operation"]
        inputIndices["Input Character<br/>Indices"] --> indexOp
        indexOp --> oneHotOutput["One-Hot Output<br/>Tensor"]
    end
```

Sources: [util/OneHot.lua:8-10](), [util/OneHot.lua:15-18]()

## Usage in Training and Sampling

The `OneHot` module is used in both the training and sampling pipelines:

### Training Pipeline
In the training pipeline, batches of character indices are converted to one-hot vectors before being fed to the neural network.

### Sampling Pipeline
During text generation, the model outputs probability distributions over the vocabulary. These distributions are sampled to select the next character index, which can then be mapped back to the corresponding character.

## Performance Considerations

- **Memory Usage**: For a vocabulary of size V and batch size B, the one-hot encoded tensor will have size B×V.
- **Computational Efficiency**: Using the cached identity matrix and tensor indexing operations provides better performance than generating one-hot vectors from scratch.
- **Type Conversion**: The implementation ensures type compatibility by converting inputs to long integers and the eye matrix to float type.

## Summary

The `OneHot` module in char-rnn provides an efficient implementation of one-hot encoding, converting character indices to one-hot vectors for neural network processing. Its design optimizes both memory usage and computational efficiency by leveraging Torch's tensor operations and caching strategies.