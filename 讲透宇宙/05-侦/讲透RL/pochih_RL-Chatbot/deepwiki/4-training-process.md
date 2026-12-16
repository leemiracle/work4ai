<!-- source: DeepWiki mcp.deepwiki.com · repo pochih/RL-Chatbot · page 4 Training Process · fetched 2026-12-07 -->

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/RL/train.py](python/RL/train.py)
- [python/train.py](python/train.py)
- [requirements.txt](requirements.txt)

</details>



This document explains the training process for the RL-Chatbot system, which involves a two-stage approach: first training a sequence-to-sequence (Seq2Seq) model using supervised learning, and then training a reinforcement learning (RL) model using policy gradient techniques. For information about data preprocessing, see [Data Preprocessing](#4.1), and for details about the specific model architectures, see [Model Architecture](#3).

## Training Workflow Overview

The RL-Chatbot system follows a sequential training process that builds multiple models in stages:

```mermaid
flowchart TD
    A["Data Preparation"] --> B["Train Seq2Seq Model"]
    B --> C["Train Reversed Seq2Seq Model\n(Optional for RL)"]
    B --> D["Train RL Model"]
    C --> D
    
    subgraph "Training Types"
        E["'normal' training mode\n(Standard supervised learning)"]
        F["'pg' training mode\n(Policy gradient RL)"]
    end
    
    E --> B
    E --> C
    F --> D
    
    G["Word Vector Embeddings"] --> B
    G --> C
    G --> D
    
    H["Configuration Parameters\n(python/config.py)"] -.-> B
    H -.-> C
    H -.-> D
```

Sources: [python/train.py:85-194](), [python/RL/train.py:264-470](), [README.md:164-245]()

## Seq2Seq Model Training

The Seq2Seq model is trained first using supervised learning on the processed Cornell Movie-Dialogs Corpus.

```mermaid
sequenceDiagram
    participant DR as "Data_Reader"
    participant Model as "Seq2Seq_chatbot"
    participant WV as "Word_Vector"
    participant TF as "TensorFlow Session"
    
    Note over Model: Build encoder-decoder model
    Model->>TF: Register model architecture
    
    loop For each epoch
        loop For each batch
            DR->>Model: batch_X, batch_Y = generate_training_batch()
            WV->>Model: Convert words to vectors
            Model->>TF: Forward pass (train_op)
            TF->>Model: Compute loss
            TF->>Model: Backpropagate and update weights
        end
        Model->>TF: Save model checkpoint
    end
```

### Training Process Flow

1. Initialize the `Seq2Seq_chatbot` model with configuration parameters
2. Build the model architecture with an encoder and decoder
3. For each epoch:
   - Generate batches of input-output pairs using `Data_Reader`
   - Convert input words to word vectors using pre-trained embeddings
   - Compute loss and update model weights using TensorFlow's optimizer
   - Save model checkpoints periodically

### Key Implementation Details

The Seq2Seq training is implemented in `train.py` and includes:

- Word vector embedding lookups for input sequences
- Padding sequences to fixed length
- Masking for variable-length sequences
- Cross-entropy loss computation
- Gradient descent optimization

Sources: [python/train.py:85-192](), [README.md:192-196]()

## Reinforcement Learning Training

After the Seq2Seq model is trained to stability, the RL model is trained using policy gradient techniques to optimize a reward function.

```mermaid
flowchart TD
    A["Pretrained Seq2Seq Model"] --> B["PolicyGradient_chatbot"]
    C["Reversed Seq2Seq Model"] --> D["Reward Calculation"]
    
    B --> E["Generate Response\n(Action Sampling)"]
    E --> D
    
    D --> F["Reward Function"]
    F --> G["Policy Gradient Update"]
    G --> B
    
    subgraph "Reward Components"
        H["Ease of Answering"]
        I["Semantic Coherence"]
    end
    
    H --> F
    I --> F
    
    J["Word Vector Embeddings"] --> B
    K["Configuration Parameters"] -.-> B
    K -.-> F
```

### RL Training Process Flow

1. Initialize the `PolicyGradient_chatbot` model, building upon the pre-trained Seq2Seq model
2. Load a pre-trained reversed Seq2Seq model (predicts source from target)
3. For each training iteration:
   - Sample responses (actions) from the current policy
   - Evaluate actions using the reward function
   - Calculate policy gradients with respect to the rewards
   - Update the policy network parameters

### Policy Gradient Training Modes

The RL training supports two modes controlled by the `training_type` parameter in `config.py`:

| Training Type | Description |
|---------------|-------------|
| 'normal' | Standard supervised learning (same as Seq2Seq training) |
| 'pg' | Policy gradient reinforcement learning |

The training type needs to be set to 'normal' first to establish a stable model before switching to 'pg' mode for policy optimization.

Sources: [python/RL/train.py:264-468](), [README.md:218-224]()

## Reward Function Design

The reward function for the RL model combines multiple objectives to encourage responses that are both coherent and engaging.

```mermaid
flowchart LR
    A["Generated Response"] --> B["Reward Calculation"]
    
    subgraph "Reward Components"
        C["Ease of Answering\n(Avoid dull responses)"]
        D["Semantic Coherence\n(Forward & Backward model entropy)"]
        E["Information Flow\n(Optional component)"]
    end
    
    C --> B
    D --> B
    E -.-> B
    
    B --> F["Sigmoid Normalization"]
    F --> G["Final Reward Values"]
    
    H["Dull Response Set"] --> C
    I["Forward Model"] --> D
    J["Backward Model"] --> D
```

### Reward Component Details

1. **Ease of Answering**: Penalizes generic/dull responses
   - Uses a predefined set of dull responses
   - Calculates how similar the generated response is to these dull responses
   - Adds negative weight if too similar

2. **Semantic Coherence**: Rewards meaningful and contextually appropriate responses
   - Forward model: How well does the source predict the target?
   - Backward model: How well does the target predict the source?
   - Uses entropy measures from both models

3. **Information Flow**: Optional component that measures information transfer
   - Not fully implemented in the current version

The final reward is obtained by combining these components and applying a sigmoid function to normalize values.

Sources: [python/RL/train.py:217-262](), [python/RL/train.py:378-422]()

## Training Configuration and Hyperparameters

The training process is controlled by various configuration parameters defined in `config.py`.

### Common Training Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `dim_wordvec` | Dimension of word embeddings | 300 |
| `dim_hidden` | Dimension of hidden layers | 1000 |
| `n_encode_lstm_step` | Maximum number of encoding steps | 22 + 22 |
| `n_decode_lstm_step` | Maximum number of decoding steps | 22 |
| `learning_rate` | Learning rate for optimization | 0.0001 |
| `batch_size` | Number of samples per batch | 100 |
| `word_count_threshold` | Minimum word frequency to include in vocabulary | Varies |

### Training Control Parameters

| Parameter | Description |
|-----------|-------------|
| `CHECKPOINT` | Whether to resume from a checkpoint |
| `training_type` | Training type ('normal' or 'pg') |
| `start_epoch` | Starting epoch number |
| `start_batch` | Starting batch number |
| `MAX_TURNS` | Maximum dialog simulation turns |

### Training Scripts

Two main scripts control the training process:
- `./script/train.sh`: Trains the Seq2Seq model
- `./script/train_RL.sh`: Trains the RL model with policy gradient

Sources: [python/train.py:17-35](), [python/RL/train.py:25-59](), [README.md:171-240]()

## Training Progression Visualization

The following diagram shows how a model progresses through the training phases:

```mermaid
gantt
    title "RL-Chatbot Training Timeline"
    dateFormat X
    axisFormat %s
    
    section "Seq2Seq Training"
    Initial Training           :a1, 0, 30
    Fine-tuning               :a2, after a1, 10
    
    section "Reversed Model"
    Training (Optional)       :b1, 0, 30
    
    section "RL Training"
    Initial RL Integration    :c1, after a2, 10
    Policy Gradient Training  :c2, after c1, 20
    Final Tuning              :c3, after c2, 10
```

Sources: [README.md:218-224](), [python/RL/train.py:264-470]()

---

