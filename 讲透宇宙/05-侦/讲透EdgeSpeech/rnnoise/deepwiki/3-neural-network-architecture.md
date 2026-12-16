<!-- source: DeepWiki mcp.deepwiki.com · repo xiph/rnnoise · page 3 Neural Network Architecture · fetched 2026-11-25 -->

# Neural Network Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/nnet.c](src/nnet.c)
- [src/nnet.h](src/nnet.h)
- [src/parse_lpcnet_weights.c](src/parse_lpcnet_weights.c)
- [src/rnn.c](src/rnn.c)
- [src/rnn.h](src/rnn.h)

</details>



This document describes the neural network architecture used in RNNoise for real-time noise suppression. It covers the network structure, including convolutional layers, recurrent layers, and how they process audio features to estimate noise and voice activity. For information about the complete audio processing pipeline, see [Frame Processing Pipeline](#2.1).

## Overview

The RNNoise neural network is a hybrid architecture combining convolutional and recurrent layers to process audio features and estimate optimal gains for noise suppression. The network simultaneously performs voice activity detection (VAD), providing a probability that the current frame contains speech.

```mermaid
flowchart TD
    subgraph "Neural Network Architecture"
        Input["Input Features (42 dimensions)"] --> Conv1["Conv1D Layer (CONV1)"]
        Conv1 --> Conv2["Conv1D Layer (CONV2)"]
        Conv2 --> GRU1["GRU Layer (GRU1)"]
        GRU1 --> GRU2["GRU Layer (GRU2)"]
        GRU2 --> GRU3["GRU Layer (GRU3)"]
        
        Conv2 --> Cat["Feature Concatenation"]
        GRU1 --> Cat
        GRU2 --> Cat
        GRU3 --> Cat
        
        Cat --> Dense["Dense Layer (gains)"]
        Cat --> VAD["Dense Layer (VAD)"]
        
        Dense --> Output["Output Gains (22 bands)"]
        VAD --> VADOut["VAD Probability (0-1)"]
    end
```

Sources: [src/rnn.c:44-60](), [src/rnn.h:40-47]()

## Network Input and Output

### Input Features
The network processes 42-dimensional feature vectors that include:
- Pitch correlation
- Log pitch
- Normalized band energies
- Spectral features
- Previous frame's voice activity detection probability

### Outputs
The network produces two outputs:
1. **Gain values** (22 dimensions): Attenuation factors for each frequency band to suppress noise
2. **Voice Activity Detection (VAD) probability** (1 dimension): Likelihood that the current frame contains speech

Sources: [src/rnn.c:41-60]()

## Layer Architecture

### Convolutional Layers

The network begins with two 1D convolutional layers that process the input features:

```mermaid
flowchart LR
    subgraph "Convolutional Layers"
        Input["Input (42)"] --> |"compute_generic_conv1d()"| Conv1["Conv1 Layer + tanh"]
        Conv1 --> |"compute_generic_conv1d()"| Conv2["Conv2 Layer + tanh"]
    end
```

Each convolutional layer maintains a state buffer that preserves information between frames, providing temporal context:

| Layer | State Size | Activation |
|-------|------------|------------|
| Conv1 | CONV1_STATE_SIZE | tanh |
| Conv2 | CONV2_STATE_SIZE | tanh |

The convolutional operation is implemented in `compute_generic_conv1d()`, which:
1. Combines the previous state and new input
2. Applies the linear transformation
3. Applies the activation function
4. Updates the state for the next frame

Sources: [src/rnn.c:48-49](), [src/nnet.c:113-123]()

### GRU Layers (Recurrent)

The network employs three stacked Gated Recurrent Unit (GRU) layers for temporal modeling:

```mermaid
flowchart TD
    subgraph "GRU Cell Structure"
        x["Input x[t]"] --> Add1["+ (Add)"]
        h["Previous State h[t-1]"] --> |"Input Gate"| Wh1["Input Weights"]
        h --> |"Reset Gate"| Wh2["Reset Weights"]
        h --> |"Update Gate"| Wh3["Update Weights"]
        
        x --> |"Input Gate"| Wx1["Input Weights"]
        x --> |"Reset Gate"| Wx2["Reset Weights"]
        x --> |"Update Gate"| Wx3["Update Weights"]
        
        Wx1 --> Add1
        Wh1 --> Add1
        
        Wx2 --> Add2["+ (Add)"]
        Wh2 --> Add2
        
        Add1 --> Sigmoid1["sigmoid()"]
        Add2 --> Sigmoid2["sigmoid()"]
        
        Sigmoid2 --> Mult1["× (Multiply)"]
        h --> Mult1
        
        Mult1 --> Add3["+ (Add)"]
        Wx3 --> Add3
        
        Add3 --> Tanh["tanh()"]
        
        Sigmoid1 --> Mult2["× (Multiply)"]
        h --> Mult2B["1-z"]
        Mult2B --> Mult2
        
        Tanh --> Mult3["× (Multiply)"]
        Mult2B ---> Mult3
        
        Mult2 --> Add4["+ (Add)"]
        Mult3 --> Add4
        
        Add4 --> Out["New State h[t]"]
    end
```

The GRU implementation in RNNoise follows the standard formulation:

```
z = sigmoid(Wz·x + Uz·h + bz)  # Update gate
r = sigmoid(Wr·x + Ur·h + br)  # Reset gate
h̃ = tanh(Wh·x + Uh·(r ⊙ h) + bh)  # Candidate activation
h = z ⊙ h + (1-z) ⊙ h̃  # New hidden state
```

Where:
- `z` is the update gate vector
- `r` is the reset gate vector
- `h̃` is the candidate activation
- `h` is the hidden state
- `⊙` denotes element-wise multiplication

The GRU layers are arranged in a sequence, with each layer processing the output of the previous layer:

| Layer | Input | State Size | Output Size |
|-------|-------|------------|-------------|
| GRU1 | Conv2 output | GRU1_STATE_SIZE | GRU1_OUT_SIZE |
| GRU2 | GRU1 output | GRU2_STATE_SIZE | GRU2_OUT_SIZE |
| GRU3 | GRU2 output | GRU3_STATE_SIZE | GRU3_OUT_SIZE |

Sources: [src/rnn.c:50-52](), [src/nnet.c:65-94]()

### Feature Concatenation

After processing through the convolutional and GRU layers, features from multiple layers are concatenated:

```mermaid
flowchart LR
    subgraph "Feature Concatenation"
        Conv2Out["Conv2 Output"] --> Cat["Concatenation"]
        GRU1Out["GRU1 Output"] --> Cat
        GRU2Out["GRU2 Output"] --> Cat
        GRU3Out["GRU3 Output"] --> Cat
        Cat --> Combined["Combined Features"]
    end
```

This concatenation creates a rich representation that combines both short-term and long-term temporal patterns, useful for the final estimation tasks.

Sources: [src/rnn.c:53-55]()

### Output Layers

The concatenated features are processed by two separate dense layers:

1. **Gain estimation layer**: Produces gain values for each frequency band with sigmoid activation
2. **VAD estimation layer**: Produces a single voice activity detection probability with sigmoid activation

```mermaid
flowchart LR
    subgraph "Output Layers"
        Cat["Concatenated Features"] --> Dense1["Dense Layer + sigmoid()"]
        Cat --> Dense2["Dense Layer + sigmoid()"]
        Dense1 --> Gains["Gain Values (22)"]
        Dense2 --> VAD["VAD Probability (1)"]
    end
```

The sigmoid activation constrains outputs to the range [0,1], where:
- For gains: 0 means complete attenuation, 1 means no attenuation
- For VAD: 0 means no speech, 1 means speech is present

Sources: [src/rnn.c:56-57]()

## Network State Management

The RNN state is maintained across frames to provide temporal context, stored in the `RNNState` structure:

```c
typedef struct {
  float conv1_state[CONV1_STATE_SIZE];
  float conv2_state[CONV2_STATE_SIZE];
  float gru1_state[GRU1_STATE_SIZE];
  float gru2_state[GRU2_STATE_SIZE];
  float gru3_state[GRU3_STATE_SIZE];
} RNNState;
```

Each layer maintains its own state variables, which are updated after processing each frame. This allows the network to capture and utilize temporal patterns in the audio signal.

Sources: [src/rnn.h:40-46]()

## Neural Network Processing Flow

The complete processing flow through the neural network is orchestrated by the `compute_rnn()` function:

```mermaid
sequenceDiagram
    participant Input as "Input Features"
    participant Conv as "Convolutional Layers"
    participant GRU as "GRU Layers"
    participant Cat as "Feature Concatenation"
    participant Output as "Output Layers"
    
    Input->>Conv: 42-dimensional features
    Conv->>Conv: Process with Conv1 (tanh)
    Conv->>Conv: Process with Conv2 (tanh)
    Conv->>GRU: Conv2 output
    GRU->>GRU: Process with GRU1
    GRU->>GRU: Process with GRU2
    GRU->>GRU: Process with GRU3
    Conv-->>Cat: Conv2 output
    GRU-->>Cat: GRU1 output
    GRU-->>Cat: GRU2 output
    GRU-->>Cat: GRU3 output
    Cat->>Output: Concatenated features
    Output->>Output: Compute gains (sigmoid)
    Output->>Output: Compute VAD (sigmoid)
```

The function takes input features and the current RNN state, processes them through the network, and produces gain values and a VAD probability. The state is updated during this process for use with the next frame.

Sources: [src/rnn.c:44-60]()

## Activation Functions

The network uses two primary activation functions:

1. **Tanh**: Used in convolutional layers and GRU internal calculations
   - Range: [-1, 1]
   - Formula: tanh(x) = (e^x - e^-x) / (e^x + e^-x)

2. **Sigmoid**: Used in GRU gates and output layers
   - Range: [0, 1]
   - Formula: sigmoid(x) = 1 / (1 + e^-x)

These functions are applied element-wise to their inputs and help introduce non-linearity into the network, allowing it to model complex patterns.

Sources: [src/nnet.h:34-39](), [src/nnet.c:57-61]()

## Implementation Details

### Network Dimensions

The exact dimensions of each layer in the network:

| Layer | Input Size | Output Size | Activation |
|-------|------------|-------------|------------|
| Input | 42 | 42 | - |
| Conv1 | CONV1_IN_SIZE | CONV1_OUT_SIZE | tanh |
| Conv2 | CONV2_IN_SIZE | CONV2_OUT_SIZE | tanh |
| GRU1 | CONV2_OUT_SIZE | GRU1_OUT_SIZE | Internal: sigmoid/tanh |
| GRU2 | GRU1_OUT_SIZE | GRU2_OUT_SIZE | Internal: sigmoid/tanh |
| GRU3 | GRU2_OUT_SIZE | GRU3_OUT_SIZE | Internal: sigmoid/tanh |
| Dense (gains) | Concatenated features | 22 | sigmoid |
| Dense (VAD) | Concatenated features | 1 | sigmoid |

The concatenated features comprise the outputs from Conv2, GRU1, GRU2, and GRU3 layers, providing a multi-scale representation of the audio features.

Sources: [src/rnn.c:44-60](), [src/rnn.h:40-46]()

### Weight Handling

The network weights are stored in the `RNNoise` model structure and accessed during computation. The weights can be:

1. **Embedded in the library**: Compiled directly into the code
2. **Loaded at runtime**: From an external file

The `parse_lpcnet_weights.c` file provides functions for loading weights from binary files, allowing for model updating without recompilation.

Sources: [src/parse_lpcnet_weights.c:37-176]()

### Optimized Implementations

The neural network operations (linear transformations, activations) have multiple implementations optimized for different CPU architectures:

1. **Generic C implementation**: Works on all platforms
2. **SSE4.1 optimized**: For x86 processors with SSE4.1 support
3. **AVX2 optimized**: For x86 processors with AVX2 support

The appropriate implementation is selected at runtime based on the CPU capabilities, providing optimal performance across various platforms. For more details on the optimized implementations, see [Optimized Implementations](#3.2).

Sources: [src/nnet.h:98-157]()

## Summary

The RNNoise neural network architecture employs a hybrid approach combining convolutional and recurrent layers to effectively model and suppress noise in audio signals. The key features of this architecture are:

1. **Temporal modeling**: Using convolutional and GRU layers to capture patterns across time
2. **Multi-scale feature extraction**: Through layer stacking and feature concatenation
3. **Dual output**: Producing both gain estimations and voice activity detection
4. **Efficient implementation**: Optimized for real-time processing on various CPU architectures

This sophisticated yet computationally efficient architecture enables RNNoise to provide high-quality noise suppression with minimal latency, making it suitable for real-time audio applications.

---

