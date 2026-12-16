<!-- source: DeepWiki mcp.deepwiki.com · repo pochih/RL-Chatbot · page 3 Model Architecture · fetched 2026-12-07 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/RL/rl_model.py](python/RL/rl_model.py)
- [python/model.py](python/model.py)
- [requirements.txt](requirements.txt)

</details>



This document describes the neural network architectures used in the RL-Chatbot system. The system implements two primary models: a Sequence-to-Sequence (Seq2Seq) model for basic conversational response generation, and a Policy Gradient Reinforcement Learning (RL) model that builds upon the Seq2Seq foundation to optimize responses based on specific reward signals.

For information about the training process for these models, see [Training Process](#4). For details on inference and response generation, see [Inference and Evaluation](#5).

## Overview

The RL-Chatbot implements a dual-model approach:

1. **Seq2Seq Model**: A supervised learning model trained to predict the next sentence in a conversation
2. **Policy Gradient RL Model**: A reinforcement learning model that fine-tunes the Seq2Seq model using reward signals

Both models share a similar underlying architecture with an encoder-decoder framework using LSTM (Long Short-Term Memory) cells, but the RL model extends this with a policy gradient approach to optimize for specific conversational qualities.

```mermaid
flowchart TD
    subgraph "Model Architecture Overview"
        A["Input Utterance"] --> B["Word Vectors"]
        B --> C["Seq2Seq Model"]
        C --> D["Basic Response"]
        
        B --> E["Policy Gradient RL Model"]
        C -.-> E
        E --> F["Optimized Response"]
        
        G["Reward Function"] --> E
    end
```

Sources: [python/model.py](), [python/RL/rl_model.py]()

## Common Architecture Elements

Both the Seq2Seq and Policy Gradient RL models share key architectural components:

| Component | Description |
|-----------|-------------|
| Word Embeddings | 300-dimensional word vectors representing each word in the vocabulary |
| LSTM Cells | Two LSTM cells (lstm1 and lstm2) for encoding and decoding |
| Encoder-Decoder | Encoder processes input sentences, decoder generates responses |
| Shared Weights | The encoder and decoder share weights, similar to the approach in "Sequence to Sequence -- Video to Text" |

The models use two LSTM cells with the following structure:

```mermaid
classDiagram
    class LSTM1 {
        +Process input words
        +Generate internal representations
    }
    
    class LSTM2 {
        +Process concat(embedding, output1)
        +Generate output words
    }
    
    class WordEmbedding {
        +Word to vector mapping
        +Dimension: dim_hidden
    }
    
    class EncodeVector {
        +W: dim_wordvec x dim_hidden
        +b: dim_hidden
    }
    
    class EmbedWord {
        +W: dim_hidden x n_words
        +b: n_words
    }
    
    WordEmbedding --> LSTM1: word vectors
    LSTM1 --> LSTM2: output1
    LSTM2 --> EmbedWord: output2
    EncodeVector --> LSTM1: transforms input
```

Sources: [python/model.py:16-29](), [python/RL/rl_model.py:16-29]()

## Seq2Seq Model Architecture

The Seq2Seq model follows a standard encoder-decoder architecture using LSTM cells. This model is implemented in the `Seq2Seq_chatbot` class.

### Model Initialization

The model is initialized with the following parameters:

```
dim_wordvec: dimension of word embedding vectors
n_words: vocabulary size
dim_hidden: dimension of hidden state in LSTM
batch_size: number of samples per batch
n_encode_lstm_step: number of LSTM steps for encoder
n_decode_lstm_step: number of LSTM steps for decoder
```

Sources: [python/model.py:7-14]()

### Detailed Architecture

```mermaid
flowchart TD
    subgraph "Seq2Seq Model Architecture"
        A["Input Word Vectors"] --> B["Embedding Layer"]
        B --> C["LSTM1 (Encoder)"]
        C --> D["LSTM State"]
        D --> E["LSTM2 (Decoder)"]
        F["Word Embedding"] --> E
        E --> G["Output Word Probabilities"]
        G --> H["Generated Response"]
    end
```

The Seq2Seq model operates in two stages:

1. **Encoding Stage**:
   - Input sentences are converted to word vectors
   - Word vectors are processed through the LSTM1 cell
   - LSTM2 cell takes concatenated output from LSTM1 and a padding vector
   - The final state captures the meaning of the input sentence

2. **Decoding Stage**:
   - Starting with a beginning-of-sentence token
   - For each time step:
     - Current word embedding is fed to LSTM2 with LSTM1's output
     - Output probabilities are calculated for each word in vocabulary
     - The word with highest probability is selected
     - This word becomes input for the next time step

Sources: [python/model.py:31-95](), [python/model.py:97-147]()

### Model Components

```mermaid
flowchart LR
    subgraph "Seq2Seq_chatbot Components"
        A["Wemb (Word Embeddings)"] --> B["LSTM1"]
        A --> C["LSTM2"]
        B --> C
        
        D["encode_vector_W/b"] --> E["Input Transformation"]
        E --> B
        
        C --> F["embed_word_W/b"]
        F --> G["Word Probabilities"]
    end
```

Sources: [python/model.py:16-29]()

## Policy Gradient RL Model Architecture

The Policy Gradient RL model extends the Seq2Seq model by incorporating a reward function and policy gradient learning approach. This model is implemented in the `PolicyGradient_chatbot` class.

### Model Differences from Seq2Seq

While the core architecture remains similar to the Seq2Seq model, the RL model adds:

1. A reward placeholder to associate rewards with generated responses
2. A policy gradient loss calculation that incorporates the reward signal
3. Different handling of batch processing for reinforcement learning

```mermaid
flowchart TD
    subgraph "Policy Gradient RL Model"
        A["Input Word Vectors"] --> B["Seq2Seq Architecture"]
        B --> C["Generated Response"]
        C --> D["Reward Calculation"]
        D --> E["Policy Gradient Loss"]
        E --> F["Model Update"]
        F -.-> B
    end
```

Sources: [python/RL/rl_model.py:31-105]()

### Reward Calculation

The reward function evaluates generated responses based on multiple criteria, as described in the paper "Deep Reinforcement Learning for Dialogue Generation":

1. **Ease of Answering**: Penalizes responses that are difficult to answer
2. **Semantic Coherence**: Rewards responses that are semantically consistent with the conversation
3. **Information Flow**: Encourages more meaningful and diverse responses

The policy gradient approach uses these rewards to adjust the model parameters, prioritizing responses that maximize the expected reward.

```mermaid
flowchart LR
    subgraph "RL Reward Structure"
        A["Input Utterance"] --> B["Policy Network"]
        B --> C["Generated Response"]
        C --> D["Reward Function"]
        D --> E["Policy Gradient"]
        E --> F["Model Update"]
        
        subgraph "Reward Components"
            G["Ease of Answering"]
            H["Semantic Coherence"]
            I["Information Flow"]
        end
        
        G --> D
        H --> D
        I --> D
    end
```

Sources: [python/RL/rl_model.py:41-89](), [README.md:15-21]()

## Core Implementation Details

### Encoding Process

```mermaid
sequenceDiagram
    participant Input as "Input Word Vectors"
    participant Emb as "Word Embedding Layer"
    participant LSTM1 as "LSTM1 Cell"
    participant LSTM2 as "LSTM2 Cell"
    participant State as "Hidden State"
    
    Input->>Emb: Transform with encode_vector_W/b
    loop For each word in input sequence
        Emb->>LSTM1: Feed embedding at time t
        LSTM1->>State: Update hidden state
        LSTM1->>LSTM2: Pass output1
        LSTM2->>State: Update hidden state
    end
    Note right of State: Final state contains encoded meaning of input
```

Sources: [python/model.py:49-58](), [python/RL/rl_model.py:51-61]()

### Decoding Process

```mermaid
sequenceDiagram
    participant State as "Encoder Final State"
    participant Emb as "Word Embedding"
    participant LSTM1 as "LSTM1 Cell"
    participant LSTM2 as "LSTM2 Cell"
    participant Out as "Output Distribution"
    
    Note over Emb: Begin with <BOS> token
    loop For each step in output sequence
        Emb->>LSTM1: Pass padding
        State->>LSTM1: Pass encoder state
        LSTM1->>LSTM2: Pass output1
        Emb->>LSTM2: Pass current word embedding
        LSTM2->>Out: Generate word probabilities
        Out->>Emb: Select highest probability word
    end
```

Sources: [python/model.py:61-85](), [python/RL/rl_model.py:63-89]()

## Model Parameters and Hyperparameters

The model architecture is configurable through several key parameters:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `dim_wordvec` | Dimension of word embedding vectors | 300 |
| `n_words` | Vocabulary size | ~20,000 |
| `dim_hidden` | Dimension of hidden state in LSTM | 1000 |
| `batch_size` | Number of samples per batch | 64 |
| `n_encode_lstm_step` | Maximum number of words in encoder | 22 |
| `n_decode_lstm_step` | Maximum number of words in decoder | 22 |
| `lr` | Learning rate | 0.0001 |

These parameters can be adjusted in the config.py file to optimize model performance for different use cases or computational constraints.

Sources: [python/model.py:7-14](), [python/RL/rl_model.py:7-14]()

## Technical Implementation Details

The implementation uses TensorFlow 1.x with the following specific characteristics:

1. The LSTM cells are implemented using TensorFlow's `tf.contrib.rnn.BasicLSTMCell`
2. The model uses `state_is_tuple=False` for LSTM state representation
3. Word embeddings are initialized randomly in the range [-0.1, 0.1]
4. The Adam optimizer is used for both models with a learning rate of 0.0001

Both models have a dedicated generator function (`build_generator`) for inference, which allows for the generation of responses without calculating loss, making the inference process more efficient.

Sources: [python/model.py:19-20](), [python/RL/rl_model.py:19-20](), [requirements.txt:1-2]()

---

