<!-- source: DeepWiki mcp.deepwiki.com · repo pochih/RL-Chatbot · page 2 System Architecture · fetched 2026-12-07 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/RL/rl_model.py](python/RL/rl_model.py)
- [python/model.py](python/model.py)
- [requirements.txt](requirements.txt)

</details>



This document provides a high-level overview of the RL-Chatbot system architecture, detailing the major components and their interactions. The RL-Chatbot implements a conversational agent that utilizes both sequence-to-sequence (Seq2Seq) learning and reinforcement learning (RL) to generate responses that are more engaging and contextually appropriate than traditional Seq2Seq models alone.

For information about specific model implementations, see [Model Architecture](#3). For workflow details, see [Workflow and Data Flow](#2.1).

## System Overview

The system architecture consists of several interconnected components that work together to process dialog data, train models, and generate responses.

```mermaid
graph TD
    subgraph "Data Processing"
        A["Cornell Movie-Dialogs Corpus"] --> B["parse.sh Script"]
        B --> C["Processed Dialog Data (train.enc/train.dec)"]
    end
    
    subgraph "Core Models"
        D["Seq2Seq_chatbot Class"] --> F["PolicyGradient_chatbot Class"]
        G["Reversed Seq2Seq Model"] --> F
    end
    
    subgraph "Training"
        C --> H["train.py"]
        H --> D
        C --> I["RL/train.py"]
        I --> F
        D --> I
        G --> I
    end
    
    subgraph "Inference"
        J["User Input"] --> K["test.py/simulate.py"]
        D --> K
        F --> K
        K --> L["Generated Response"]
    end
    
    M["Word Vectors (word_vector.bin)"] --> D
    M --> F
    M --> G
    
    N["config.py Parameters"] --> H
    N --> I
    N --> K
```

Sources: [README.md:5-22](), [python/model.py:6-30](), [python/RL/rl_model.py:6-30]()

## Core Components

The RL-Chatbot system consists of the following core components:

1. **Model Classes**:
   - `Seq2Seq_chatbot`: The base model for sequence-to-sequence learning
   - `PolicyGradient_chatbot`: The reinforcement learning model that extends Seq2Seq

2. **Data Processing**:
   - Parsing scripts to process the Cornell Movie-Dialogs Corpus into training data
   - Word vector embeddings to represent semantic meaning

3. **Training Pipeline**:
   - Sequential training approach: first Seq2Seq, then RL
   - Reversed model for enhancing reward calculation

4. **Inference System**:
   - Single response generation
   - Dialog simulation capabilities

### Model Classes

The system implements two primary model classes:

#### Seq2Seq_chatbot

The `Seq2Seq_chatbot` class defined in [python/model.py:6-148]() implements a sequence-to-sequence model with two LSTM layers.

```mermaid
graph TD
    subgraph "Seq2Seq_chatbot Architecture"
        A["Input Word Vectors"] --> B["Encoder (LSTM1)"]
        B --> C["Context Vector"]
        C --> D["Decoder (LSTM2)"]
        D --> E["Output Word Probabilities"]
    end
    
    subgraph "Key Methods"
        F["build_model()"] --> G["build_generator()"]
    end
    
    subgraph "Key Components"
        H["Wemb: Word Embedding Matrix"] --> A
        I["encode_vector_W/b: Encoding Weights/Bias"] --> B
        J["embed_word_W/b: Decoding Weights/Bias"] --> E
    end
```

Sources: [python/model.py:6-30](), [python/model.py:31-96](), [python/model.py:97-148]()

The `Seq2Seq_chatbot` initialization [python/model.py:7-30]() sets up the TensorFlow variables and LSTM cells. The model includes:

- Word embedding matrix (`Wemb`) for converting word indices to vectors
- Two LSTM cells for encoding and decoding
- Encoding and decoding weight matrices for transforming between word vectors and hidden states
- Methods for building the training model and the generation model

#### PolicyGradient_chatbot

The `PolicyGradient_chatbot` class defined in [python/RL/rl_model.py:6-166]() extends the Seq2Seq architecture with reinforcement learning capabilities:

```mermaid
graph TD
    subgraph "PolicyGradient_chatbot Architecture"
        A["Input Word Vectors"] --> B["Encoder (LSTM1)"]
        B --> C["Context Vector"]
        C --> D["Decoder (LSTM2)"]
        D --> E["Output Word Probabilities"]
        E --> F["Reward Function"]
        F --> G["Policy Gradient Update"]
        G --> B
    end
    
    subgraph "Key Methods"
        H["build_model()"] --> I["build_generator()"]
    end
    
    subgraph "Key Variables"
        J["reward: Reward Placeholder"] --> F
        K["entropies: Cross-Entropy Losses"] --> G
        L["pg_loss: Policy Gradient Loss"] --> G
    end
```

Sources: [python/RL/rl_model.py:6-30](), [python/RL/rl_model.py:31-106](), [python/RL/rl_model.py:107-166]()

The RL model adds:
- A reward placeholder [python/RL/rl_model.py:41]() to receive feedback on generated responses
- Policy gradient loss calculation [python/RL/rl_model.py:86-89]() to update the model based on rewards
- The same encoding-decoding structure as the Seq2Seq model, but with optimizations guided by the reward signal

## Component Interactions

The following class diagram illustrates how the components interact with each other:

```mermaid
classDiagram
    class Seq2Seq_chatbot {
        +dim_wordvec
        +n_words
        +dim_hidden
        +batch_size
        +build_model()
        +build_generator()
    }
    
    class PolicyGradient_chatbot {
        +dim_wordvec
        +n_words
        +dim_hidden
        +batch_size
        +build_model()
        +build_generator()
    }
    
    class DataReader {
        +generate_training_batch()
        +get_batch_num()
    }
    
    class WordVectors {
        +model/word_vector.bin
    }
    
    class Scripts {
        +train.sh
        +train_RL.sh
        +test.sh
        +test_RL.sh
        +simulate.sh
        +run.sh
    }
    
    class Config {
        +python/config.py
    }
    
    Seq2Seq_chatbot -- WordVectors : uses
    PolicyGradient_chatbot -- WordVectors : uses
    Seq2Seq_chatbot -- DataReader : trains on
    PolicyGradient_chatbot -- DataReader : trains on
    Scripts -- Seq2Seq_chatbot : manages
    Scripts -- PolicyGradient_chatbot : manages
    Config -- Scripts : configures
    PolicyGradient_chatbot -- Seq2Seq_chatbot : builds upon
```

Sources: [python/model.py:6-30](), [python/RL/rl_model.py:6-30](), [README.md:78-125](), [README.md:128-161]()

## Training and Inference Pipelines

### Training Workflow

The training process follows a sequential approach, with the Seq2Seq model trained first, followed by the RL model:

```mermaid
flowchart TD
    A["Download Cornell Movie-Dialogs Corpus"] --> B["Run parse.sh"]
    B --> C["Processed Data (train.enc/train.dec)"]
    
    C --> D["Train Seq2Seq Model (train.sh)"]
    D --> E["Trained Seq2Seq Model"]
    
    C --> F["Train Reversed Seq2Seq Model"]
    F --> G["Reversed Model"]
    
    E --> H["Train RL Model (train_RL.sh)"]
    G --> H
    H --> I["Trained RL Model"]
    
    J["Word Vectors (word_vector.bin)"] --> D
    J --> F
    J --> H
    
    K["config.py Parameters"] --> D
    K --> F
    K --> H
```

Sources: [README.md:164-246]()

Key aspects of the training workflow:

1. **Data Preparation**: The Cornell Movie-Dialogs Corpus is processed into encoder/decoder format pairs
2. **Seq2Seq Training**: The base sequence-to-sequence model is trained first
3. **Reversed Model Training**: A separate model that predicts source from target is also trained
4. **RL Training**: The policy gradient model builds upon the pre-trained Seq2Seq model and uses the reversed model for reward calculation

The training process requires setting appropriate parameters in `config.py`, including the training type ('normal' for Seq2Seq, 'pg' for policy gradient).

### Inference Workflow

For generating responses, the system provides two main options:

```mermaid
flowchart LR
    A["User Input"] --> B{"Model Selection"}
    B -->|"Seq2Seq (S2S)"| C["run.sh (S2S)"]
    B -->|"RL"| D["run.sh (RL)"]
    
    C --> E{"Generation Type"}
    D --> E
    
    E -->|"Single Response"| F["run.sh"]
    E -->|"Dialog Simulation"| G["simulate.sh"]
    
    G --> H{"Simulation Type"}
    H -->|"1"| I["Consider Last Sentence"]
    H -->|"2"| J["Consider Last Two Sentences"]
    
    I --> K["Generated Response"]
    J --> K
    F --> K
```

Sources: [README.md:78-125](), [README.md:128-161]()

The inference pipeline allows:

1. **Model Selection**: Choose between Seq2Seq and RL models
2. **Generation Mode**: Generate either a single response or simulate a dialog
3. **Context Consideration**: For dialog simulation, specify whether to consider only the last sentence (type 1) or the last two sentences (type 2)

## File Structure

The following table outlines the key files in the repository and their roles:

| File | Description |
|------|-------------|
| python/model.py | Implements the `Seq2Seq_chatbot` class |
| python/RL/rl_model.py | Implements the `PolicyGradient_chatbot` class |
| python/config.py | Contains configuration parameters for training and inference |
| python/train.py | Script for training the Seq2Seq model |
| python/RL/train.py | Script for training the RL model |
| python/test.py | Script for testing the Seq2Seq model |
| python/RL/test.py | Script for testing the RL model |
| script/train.sh | Shell script for running the Seq2Seq training pipeline |
| script/train_RL.sh | Shell script for running the RL training pipeline |
| script/test.sh | Shell script for testing the Seq2Seq model |
| script/simulate.sh | Shell script for simulating dialogs |
| script/run.sh | Shell script for generating single responses |
| requirements.txt | Lists dependencies: TensorFlow, Gensim, NumPy |

Sources: [README.md](), [requirements.txt:1-4]()

## System Dependencies

The system relies on the following key dependencies listed in [requirements.txt:1-4]():

- TensorFlow 1.0.1 (CPU and GPU versions)
- Gensim 1.0.1 (for word vector processing)
- NumPy 1.12.* (for numerical operations)

The system is designed to run with Python 2.7 for most components, while data parsing scripts use Python 3.

Sources: [README.md:268-274](), [requirements.txt:1-4]()

## Data Flow

```mermaid
flowchart LR
    A["Cornell Movie-Dialogs Corpus"] --> B["parse.sh"]
    B --> C["Processed Dialog Data (train.enc/train.dec)"]
    
    C --> D["train.py"]
    D --> E["Trained Seq2Seq Model"]
    
    C --> F["RL/train.py"]
    E --> F
    F --> G["Trained RL Model"]
    
    H["User Input"] --> I["test.py/simulate.py"]
    E --> I
    G --> I
    I --> J["Generated Response"]
    
    K["Word Vectors (word_vector.bin)"] --> D
    K --> F
```

Sources: [README.md:78-125](), [README.md:164-267]()

The data flow begins with raw conversation data from the Cornell Movie-Dialogs Corpus, which is processed into encoder-decoder pairs. These pairs, along with word vectors, are used to train the Seq2Seq model. The trained Seq2Seq model then serves as a foundation for training the RL model. During inference, user input flows through either the Seq2Seq or RL model to generate responses.

---

