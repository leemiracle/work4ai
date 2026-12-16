<!-- source: DeepWiki mcp.deepwiki.com · repo google/trax · page 3 Models · fetched 2026-11-17 -->

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trax/layers/research/rel_attention.py](trax/layers/research/rel_attention.py)
- [trax/layers/research/rel_attention_test.py](trax/layers/research/rel_attention_test.py)
- [trax/layers/research/resampling.py](trax/layers/research/resampling.py)
- [trax/layers/rnn.py](trax/layers/rnn.py)
- [trax/models/__init__.py](trax/models/__init__.py)
- [trax/models/atari_cnn.py](trax/models/atari_cnn.py)
- [trax/models/atari_cnn_test.py](trax/models/atari_cnn_test.py)
- [trax/models/neural_gpu.py](trax/models/neural_gpu.py)
- [trax/models/neural_gpu_test.py](trax/models/neural_gpu_test.py)
- [trax/models/resnet.py](trax/models/resnet.py)
- [trax/models/resnet_test.py](trax/models/resnet_test.py)
- [trax/models/rl_test.py](trax/models/rl_test.py)
- [trax/models/rnn.py](trax/models/rnn.py)
- [trax/models/rnn_test.py](trax/models/rnn_test.py)
- [trax/models/transformer.py](trax/models/transformer.py)
- [trax/models/transformer_test.py](trax/models/transformer_test.py)

</details>



## Purpose and Scope

This document provides an overview of the neural network model implementations in Trax. These models are built on top of the [Layer System](#2.1) and can be integrated with the [Training System](#2.2) for efficient experimentation and learning. We cover sequence models like Transformers and RNNs, vision models like ResNet, and reinforcement learning models, as well as their relationships and key implementations.

## Model Hierarchy

The models in Trax are organized into multiple categories based on their architecture and intended applications:

```mermaid
graph TD
    subgraph "Trax Models"
        A["Models"] --> B["Sequence Models"]
        A --> C["Vision Models"]
        A --> D["Reinforcement Learning Models"]
        
        B --> E["Transformer"]
        B --> F["RNN"]
        B --> G["Reformer"]
        
        E --> H["TransformerLM"]
        E --> I["TransformerEncoder"]
        E --> J["TransformerDecoder"]
        
        F --> K["RNNLM"]
        F --> L["GRULM"]
        F --> M["LSTMSeq2SeqAttn"]
        
        G --> N["ReformerLM"]
        G --> O["ReformerShortenLM"]
        
        C --> P["ResNet50"]
        C --> Q["WideResnet"]
        C --> R["AtariCNN"]
        
        D --> S["Policy"]
        D --> T["Value"]
        D --> U["PolicyAndValue"]
        D --> V["Quality"]
    end
```

Sources: [trax/models/__init__.py:16-92](), [trax/models/transformer.py:16-617](), [trax/models/rnn.py:16-227]()

## Sequence Models

### Transformer Models

Transformer architectures are based on the "Attention Is All You Need" paper and form a core part of Trax's sequence processing capabilities.

```mermaid
graph TD
    subgraph "Transformer Models"
        A["Transformer"] --> B["Input Embedding"]
        A --> C["Encoder Stack"]
        A --> D["Decoder Stack"]
        A --> E["Output Linear"]
        
        C --> F["EncoderBlock × n_encoder_layers"]
        F --> G["Self-Attention"]
        F --> H["FeedForward"]
        
        D --> I["DecoderBlock × n_decoder_layers"]
        I --> J["Causal Self-Attention"]
        I --> K["Encoder-Decoder Attention"]
        I --> L["FeedForward"]
        
        M["TransformerLM"] --> N["Embedding"]
        M --> O["ShiftRight"]
        M --> P["PositionalEncoding"]
        M --> Q["DecoderBlock × n_layers"]
        M --> R["Dense(vocab_size)"]
    end
```

The Transformer model components include:

- **TransformerLM** [trax/models/transformer.py:193-264](): A language model using only the decoder part of the Transformer. It takes token sequences and outputs next-token predictions.

- **TransformerEncoder** [trax/models/transformer.py:37-108](): Implements a Transformer encoder for classification tasks. Processes input sequences and produces fixed-size representations.

- **TransformerDecoder** [trax/models/transformer.py:111-190](): Implements a Transformer decoder that can generate sequences based on encoded representations.

- **Transformer** [trax/models/transformer.py:267-390](): The complete encoder-decoder model for sequence-to-sequence tasks like translation.

Key architectural elements:

- **EncoderBlock** [trax/models/transformer.py:393-449](): Self-attention followed by feed-forward layers
- **DecoderBlock** [trax/models/transformer.py:452-509](): Causal attention, encoder-decoder attention, and feed-forward layers
- **EncoderDecoderBlock** [trax/models/transformer.py:512-578](): Specialized blocks for the encoder-decoder interface

Sources: [trax/models/transformer.py:16-617]()

### RNN Models

Recurrent Neural Network models provide sequence processing with state retention capabilities:

```mermaid
graph TD
    subgraph "RNN Models"
        A["RNNLM"] --> B["ShiftRight"]
        A --> C["Embedding"]
        A --> D["MultiRNNCell"]
        A --> E["Dense(vocab_size)"]
        
        D --> F["LSTMCell × n_layers"]
        
        G["GRULM"] --> H["ShiftRight"]
        G --> I["Embedding"]
        G --> J["GRU × n_layers"]
        G --> K["Dense(vocab_size)"]
        
        L["LSTMSeq2SeqAttn"] --> M["LSTM Encoder"]
        L --> N["LSTM Decoder"]
        L --> O["AttentionQKV"]
        L --> P["Dense(target_vocab_size)"]
    end
```

The main RNN-based models are:

- **RNNLM** [trax/models/rnn.py:22-85](): A language model using LSTM cells, predicting the next token in a sequence.

- **GRULM** [trax/models/rnn.py:88-122](): A language model using GRU cells, similar to RNNLM but with a different cell type.

- **LSTMSeq2SeqAttn** [trax/models/rnn.py:127-226](): A sequence-to-sequence model with an LSTM encoder, LSTM decoder, and attention mechanism. Suitable for translation and similar tasks.

Key components:

- **LSTMCell** [trax/layers/rnn.py:28-77](): Implementation of Long Short-Term Memory cell
- **GRUCell** [trax/layers/rnn.py:134-180](): Implementation of Gated Recurrent Unit cell

Sources: [trax/models/rnn.py:16-227](), [trax/layers/rnn.py:16-367]()

### Reformer Models

Reformer models are memory-efficient Transformer variants that can process longer sequences:

- **ReformerLM**: A language model using the Reformer architecture, employing memory-efficient techniques
- **ReformerShortenLM**: A Reformer language model with input sequence length reduction capabilities

The Reformer improves memory efficiency through:
- Locality-sensitive hashing for attention computation
- Reversible residual layers for memory-efficient backpropagation

Sources: Referenced in [trax/models/__init__.py:26]()

## Vision Models

### ResNet Models

Residual Networks for computer vision tasks:

```mermaid
graph TD
    subgraph "ResNet Architecture"
        A["Resnet50"] --> B["Initial Conv + Pool"]
        A --> C["ConvBlock + IdentityBlocks"]
        A --> D["ConvBlock + IdentityBlocks"]
        A --> E["ConvBlock + IdentityBlocks"]
        A --> F["ConvBlock + IdentityBlocks"]
        A --> G["AvgPool"]
        A --> H["Dense(n_output_classes)"]
        
        I["ConvBlock"] --> J["Conv(1×1)"]
        I --> K["BatchNorm + ReLU"]
        I --> L["Conv(3×3)"]
        I --> M["BatchNorm + ReLU"]
        I --> N["Conv(1×1)"]
        I --> O["BatchNorm"]
        I --> P["Residual Connection"]
        I --> Q["ReLU"]
        
        R["IdentityBlock"] --> S["Conv(1×1)"]
        R --> T["BatchNorm + ReLU"]
        R --> U["Conv(3×3)"]
        R --> V["BatchNorm + ReLU"]
        R --> W["Conv(1×1)"]
        R --> X["BatchNorm"]
        R --> Y["Residual Connection"]
        R --> Z["ReLU"]
    end
```

The ResNet implementations include:

- **Resnet50** [trax/models/resnet.py:67-115](): A 50-layer ResNet for image classification, using residual connections to enable training very deep networks.

- **WideResnet** [trax/models/resnet.py:144-172](): A variant of ResNet with wider layers instead of greater depth, often used for CIFAR-10/100 classification.

Key building blocks:

- **ConvBlock** [trax/models/resnet.py:21-43](): Convolutional block with residual connection
- **IdentityBlock** [trax/models/resnet.py:46-64](): Residual block without dimension change

Sources: [trax/models/resnet.py:16-173]()

### Atari CNN Models

Models specifically designed for reinforcement learning in Atari environments:

```mermaid
graph TD
    subgraph "Atari CNN Models"
        A["AtariCnn"] --> B["BytesToFloats"]
        A --> C["FrameStack(n_frames)"]
        A --> D["Conv Layers"]
        A --> E["Flatten"]
        A --> F["Dense + ReLU"]
        
        G["AtariCnnBody"] --> H["BytesToFloats"]
        G --> I["FrameStack(n_frames)"]
        G --> J["Conv Layers (DQN Architecture)"]
        G --> K["Flatten"]
        G --> L["Dense + ReLU"]
        
        M["FrameStackMLP"] --> N["FrameStack(n_frames)"]
        M --> O["Dense Layers"]
    end
```

The CNN models for Atari games include:

- **AtariCnn** [trax/models/atari_cnn.py:41-58](): A simple CNN for processing Atari game frames, with two convolutional layers.

- **AtariCnnBody** [trax/models/atari_cnn.py:61-85](): A more complex CNN matching the architecture used in original DQN papers, with three convolutional layers.

- **FrameStackMLP** [trax/models/atari_cnn.py:88-97](): A multilayer perceptron for environments where full CNN processing isn't needed.

Key function:
- **_FrameStack** [trax/models/atari_cnn.py:21-33](): Stacks multiple consecutive frames together along the channel dimension

Sources: [trax/models/atari_cnn.py:16-102]()

## Neural GPU Model

The Neural GPU is a specialized architecture for algorithmic tasks:

```mermaid
graph TD
    subgraph "Neural GPU"
        A["NeuralGPU"] --> B["Embedding(vocab_size, d_feature)"]
        A --> C["ConvDiagonalGRU × steps"]
        A --> D["Dense(vocab_size)"]
        
        E["ConvDiagonalGRU"] --> F["Conv(units, kernel_size)"]
        E --> G["DiagonalGate"]
        E --> H["HardSigmoid"]
        E --> I["HardTanh"]
    end
```

- **NeuralGPU** [trax/models/neural_gpu.py:58-77](): Implements the Neural GPU architecture for sequence-to-sequence tasks like arithmetic or sorting, using convolutional GRU cells with diagonal gating.

Sources: [trax/models/neural_gpu.py:16-78]()

## Reinforcement Learning Models

Models specialized for reinforcement learning tasks:

```mermaid
graph TD
    subgraph "RL Models"
        A["Policy"] --> B["Policy Head Network"]
        A --> C["Distribution Parameters"]
        
        D["Value"] --> E["Value Network"]
        D --> F["State Value"]
        
        G["PolicyAndValue"] --> H["Shared Network"]
        H --> I["Policy Head"]
        H --> J["Value Head"]
        
        K["Quality"] --> L["Q-function Network"]
        K --> M["Action Values"]
    end
```

- **Policy**: Represents a policy mapping states to action distributions
- **Value**: Represents a value function estimating expected returns from states
- **PolicyAndValue**: Joint model representing both policy and value function
- **Quality**: Represents a Q-function for state-action value estimation

Sources: Referenced in [trax/models/__init__.py:84-87]()

## Model Configuration and Customization

Trax uses Gin configuration for flexible model construction. The models module provides pre-configured model factories that can be customized:

```python
# Example of model instantiation
from trax.models import transformer

# Create a TransformerLM model
model = transformer.TransformerLM(
    vocab_size=32000,
    d_model=512,
    d_ff=2048,
    n_layers=6,
    n_heads=8,
    max_len=2048,
    mode='train'
)
```

Model configurations include standard hyperparameters like:
- Vocabulary sizes for embedding layers
- Hidden dimension sizes (`d_model`, `d_ff`)
- Number of layers and attention heads
- Maximum sequence lengths
- Dropout rates
- Training/evaluation mode

Sources: [trax/models/__init__.py:37-92](), [trax/models/transformer.py:25-34]()

## Research Models

Beyond the standard models, Trax includes several research variants:

- **BERT**: Bidirectional Encoder Representations from Transformers
- **ConfigurableTransformer**: Transformer with highly configurable parameters
- **ReZeroTransformer**: Transformer with ReZero initialization
- **LayerDropTransformer**: Transformer with layer dropping for regularization
- **Transformer2**: Enhanced Transformer variant
- **HourglassLM**: Hourglass-shaped language model

Sources: Referenced in [trax/models/__init__.py:27-34](), [trax/models/__init__.py:47-56](), [trax/models/__init__.py:63-76](), [trax/models/__init__.py:81-92]()

## Table of Model Variants and Applications

| Model Category | Variants | Key Applications |
|----------------|----------|------------------|
| Transformer | TransformerLM, TransformerEncoder, TransformerDecoder, Transformer | Language modeling, Classification, Translation |
| RNN | RNNLM, GRULM, LSTMSeq2SeqAttn | Language modeling, Sequence generation, Translation |
| Reformer | ReformerLM, ReformerShortenLM | Long-sequence language modeling |
| ResNet | Resnet50, WideResnet | Image classification |
| Atari CNN | AtariCnn, AtariCnnBody | Reinforcement learning for Atari games |
| Neural GPU | NeuralGPU | Algorithmic tasks (sorting, arithmetic) |
| RL | Policy, Value, PolicyAndValue, Quality | Reinforcement learning agents |

Sources: [trax/models/__init__.py:16-92]()

---

