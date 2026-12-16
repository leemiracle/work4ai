<!-- source: DeepWiki mcp.deepwiki.com · repo labmlai/annotated_deep_learning_paper_implementations · page 5 Recurrent Networks · fetched 2026-11-13 -->

# Recurrent Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [docs/graphs/gat/index.html](docs/graphs/gat/index.html)
- [docs/graphs/gatv2/experiment.html](docs/graphs/gatv2/experiment.html)
- [docs/graphs/gatv2/index.html](docs/graphs/gatv2/index.html)
- [docs/transformers/feedback/readme.html](docs/transformers/feedback/readme.html)
- [labml_nn/graphs/gat/__init__.py](labml_nn/graphs/gat/__init__.py)
- [labml_nn/graphs/gat/experiment.py](labml_nn/graphs/gat/experiment.py)
- [labml_nn/graphs/gatv2/__init__.py](labml_nn/graphs/gatv2/__init__.py)
- [labml_nn/graphs/gatv2/experiment.py](labml_nn/graphs/gatv2/experiment.py)
- [labml_nn/hypernetworks/__init__.py](labml_nn/hypernetworks/__init__.py)
- [labml_nn/hypernetworks/experiment.py](labml_nn/hypernetworks/experiment.py)
- [labml_nn/hypernetworks/hyper_lstm.py](labml_nn/hypernetworks/hyper_lstm.py)
- [labml_nn/lstm/__init__.py](labml_nn/lstm/__init__.py)
- [labml_nn/recurrent_highway_networks/__init__.py](labml_nn/recurrent_highway_networks/__init__.py)
- [utils/__init__.py](utils/__init__.py)
- [utils/sitemap.py](utils/sitemap.py)

</details>



This page provides an overview of the recurrent neural network implementations in the `labml_nn` repository. Recurrent networks are a family of neural network architectures designed to process sequential data by maintaining hidden states that capture information from previous elements in the sequence.

## Overview of Recurrent Network Architectures

The repository implements several recurrent neural network architectures, each with their own strengths:

```mermaid
graph TD
    RecurrentNetworks["Recurrent Networks"] --> LSTM["LSTM: Long Short-Term Memory"]
    RecurrentNetworks --> RHN["RHN: Recurrent Highway Networks"]
    RecurrentNetworks --> HyperLSTM["HyperLSTM: Hypernetwork LSTM"]
    
    LSTM --> LSTMCell["LSTMCell Class"]
    LSTM --> LSTMModel["LSTM Class (multi-layer)"]
    
    RHN --> RHNCell["RHNCell Class"]
    RHN --> RHNModel["RHN Class (multi-layer)"]
    
    HyperLSTM --> HyperLSTMCell["HyperLSTMCell Class"]
    HyperLSTM --> HyperLSTMModel["HyperLSTM Class (multi-layer)"]
```

Each implementation follows a common pattern:
1. A cell class that implements the core recurrent unit for a single timestep
2. A model class that composes multiple cells to form a multi-layer network

Sources: [labml_nn/lstm/__init__.py](), [labml_nn/recurrent_highway_networks/__init__.py](). [labml_nn/hypernetworks/hyper_lstm.py]()

## Implementation Framework

The module provides base implementations with a consistent interface for different recurrent networks:

```mermaid
graph LR
    subgraph "Interface Pattern"
        Cell["Cell Class"] -- "processes single timestep" --> x_t["Input x_t"] 
        Cell -- "maintains" --> State["Internal State"]
        Cell -- "outputs" --> h_t["Hidden State h_t"]
        x_t --> Cell
        
        Model["Model Class"] -- "stacks" --> Cell
        Model -- "processes" --> Sequence["Input Sequence"]
        Model -- "outputs" --> OutputSequence["Output Sequence"]
    end
```

Sources: [labml_nn/lstm/__init__.py:20-101](), [labml_nn/lstm/__init__.py:103-158]()

## Long Short-Term Memory (LSTM)

LSTM networks are designed to overcome the vanishing gradient problem in standard RNNs, enabling them to learn long-term dependencies.

### LSTM Cell Architecture

The LSTM cell maintains two types of states:
- **Cell state (c)**: Long-term memory 
- **Hidden state (h)**: Output/short-term memory

It uses four gates to control information flow:

```mermaid
graph TD
    x["Input (x_t)"] --> InputTransform["Input Linear Layer"]
    h_prev["Previous Hidden State (h_{t-1})"] --> HiddenTransform["Hidden Linear Layer"]
    
    InputTransform --> Gates["Gates ifgo"]
    HiddenTransform --> Gates
    
    Gates --> i["Input Gate (i_t)"]
    Gates --> f["Forget Gate (f_t)"]
    Gates --> g["Cell Input (g_t)"]
    Gates --> o["Output Gate (o_t)"]
    
    i --> mul1["×"]
    g --> mul1
    
    f --> mul2["×"]
    c_prev["Previous Cell State (c_{t-1})"] --> mul2
    
    mul1 --> add["+"]
    mul2 --> add
    
    add --> c["New Cell State (c_t)"]
    
    c --> tanh["tanh"]
    tanh --> mul3["×"]
    o --> mul3
    
    mul3 --> h["New Hidden State (h_t)"]
```

The update equations for the LSTM cell are:

```
i_t = σ(W_xi * x_t + W_hi * h_{t-1} + b_i)
f_t = σ(W_xf * x_t + W_hf * h_{t-1} + b_f)
g_t = tanh(W_xg * x_t + W_hg * h_{t-1} + b_g)
o_t = σ(W_xo * x_t + W_ho * h_{t-1} + b_o)

c_t = f_t ⊙ c_{t-1} + i_t ⊙ g_t
h_t = o_t ⊙ tanh(c_t)
```

Where ⊙ represents element-wise multiplication.

Sources: [labml_nn/lstm/__init__.py:20-101]()

### LSTM Implementation Details

The `LSTMCell` class efficiently implements the cell by:
1. Combining linear transformations for all gates into a single operation
2. Optionally applying layer normalization
3. Computing gate activations in parallel

The `LSTM` class creates a multi-layer LSTM by:
1. Stacking multiple `LSTMCell` instances
2. Processing time steps sequentially
3. Feeding each layer's output to the next layer

Sources: [labml_nn/lstm/__init__.py:20-101](), [labml_nn/lstm/__init__.py:103-158]()

## Recurrent Highway Networks (RHN)

Recurrent Highway Networks extend recurrent architectures with highway connections, enabling deeper processing within a single time step.

### RHN Cell Architecture

The RHN cell relies on a state vector and highway layers that allow information to flow through multiple transformations:

```mermaid
graph TD
    x["Input (x_t)"] --> d0["Depth Layer 0"]
    s_prev["Previous State (s_{t-1})"] --> d0
    
    d0 --> h0["Transform h_0"]
    d0 --> g0["Gate g_0"]
    d0 --> c0["Carry Gate c_0 = 1-g_0"]
    
    h0 --> mul1["×"]
    g0 --> mul1
    
    s_prev --> mul2["×"]
    c0 --> mul2
    
    mul1 --> add1["+"]
    mul2 --> add1
    
    add1 --> s0["Intermediate State s_0"]
    
    s0 --> d1["Depth Layer 1"]
    d1 --> h1["Transform h_1"]
    d1 --> g1["Gate g_1"]
    d1 --> c1["Carry Gate c_1 = 1-g_1"]
    
    h1 --> mul3["×"]
    g1 --> mul3
    
    s0 --> mul4["×"]
    c1 --> mul4
    
    mul3 --> add2["+"]
    mul4 --> add2
    
    add2 --> sD["Final State (s_t)"]
```

The update equations for the RHN cell are:

```
h_d^t = tanh(W_h^d * s_{d-1}^t)
g_d^t = σ(W_g^d * s_{d-1}^t)
c_d^t = 1 - g_d^t  # Coupled gate

s_d^t = h_d^t ⊙ g_d^t + s_{d-1}^t ⊙ c_d^t
```

Where `d` represents the depth layer index from 0 to D.

Sources: [labml_nn/recurrent_highway_networks/__init__.py:19-107]()

### RHN Implementation Details

The `RHNCell` class implements a single RHN cell with:
1. Configurable depth of highway layers
2. Combined linear transformations for h and g gates
3. Coupled gates where c = 1-g for simplicity

The `RHN` class implements a multi-layer RHN by:
1. Stacking multiple `RHNCell` instances
2. Processing time steps sequentially
3. Passing each layer's output to the next layer

Sources: [labml_nn/recurrent_highway_networks/__init__.py:19-107](), [labml_nn/recurrent_highway_networks/__init__.py:110-164]()

## HyperLSTM

HyperLSTM is an innovative approach where a smaller network (the hypernetwork) dynamically generates parameters for a larger LSTM network.

### HyperLSTM Architecture

The HyperLSTM consists of:

```mermaid
graph TD
    x["Input (x_t)"] --> concat["Concatenate [h_{t-1}, x_t]"]
    h_prev["Previous Hidden State (h_{t-1})"] --> concat
    
    concat --> hyper_lstm["Hypernetwork (Small LSTM)"]
    h_hat_prev["Previous Hyper Hidden State"] --> hyper_lstm
    c_hat_prev["Previous Hyper Cell State"] --> hyper_lstm
    
    hyper_lstm --> h_hat["New Hyper Hidden State"]
    hyper_lstm --> c_hat["New Hyper Cell State"]
    
    h_hat --> z_h["Feature Vectors z_h"]
    h_hat --> z_x["Feature Vectors z_x"]
    h_hat --> z_b["Feature Vectors z_b"]
    
    z_h --> d_h["Scaling Vectors d_h"]
    z_x --> d_x["Scaling Vectors d_x"]
    z_b --> d_b["Bias Vectors d_b"]
    
    d_h --> scaled_weights["Scaled Weight Matrices"]
    W_h["Base Weight Matrices"] --> scaled_weights
    
    h_prev --> transformed_h["h Transform"]
    scaled_weights --> transformed_h
    
    x --> transformed_x["x Transform"] 
    scaled_weights --> transformed_x
    
    transformed_h --> gates["LSTM Gates i,f,g,o"]
    transformed_x --> gates
    d_b --> gates
    
    gates --> c["New Cell State (c_t)"]
    c_prev["Previous Cell State (c_{t-1})"] --> c
    
    c --> h["New Hidden State (h_t)"]
```

Key innovation: Rather than computing weights directly, the hypernetwork generates scaling factors that dynamically modify the base weight matrices of the main LSTM.

Sources: [labml_nn/hypernetworks/hyper_lstm.py:81-199]()

### HyperLSTM Implementation Details

The `HyperLSTMCell` class:
1. Uses a small LSTM (hypernetwork) to generate feature vectors
2. Transforms these into scaling vectors for weights and biases
3. Applies scaled weights to compute gate activations efficiently
4. Uses layer normalization for better performance

The `HyperLSTM` class:
1. Stacks multiple `HyperLSTMCell` instances
2. Maintains both main LSTM states and hypernetwork states
3. Processes sequences step by step as in standard LSTM

Sources: [labml_nn/hypernetworks/hyper_lstm.py:81-199](), [labml_nn/hypernetworks/hyper_lstm.py:202-273]()

## Training and Usage

The recurrent network implementations can be used for sequence modeling tasks like language modeling and text generation. The repository includes training code for experimentation:

```mermaid
graph TD
    subgraph "AutoregressiveModel"
        Embedding["Token Embedding"] --> RecurrentNetwork["Recurrent Network (LSTM/RHN/HyperLSTM)"]
        RecurrentNetwork --> OutputGenerator["Linear Output Layer"]
    end
    
    subgraph "Training Configuration"
        ModelConfig["Model (d_model=512)"]
        DataConfig["Data (Shakespeare)"]
        TrainingConfig["Training (Adam, lr=2.5e-4)"]
    end
    
    InputText["Input Tokens"] --> Embedding
    OutputGenerator --> Predictions["Next Token Predictions"]
    
    ModelConfig --> AutoregressiveModel
    DataConfig --> TrainingLoop["Training Loop"]
    TrainingConfig --> TrainingLoop
    
    AutoregressiveModel --> TrainingLoop
```

The `experiment.py` file in the `hypernetworks` module demonstrates how to configure and train these networks on the Shakespeare dataset for text generation.

Sources: [labml_nn/hypernetworks/experiment.py:13-31](), [labml_nn/hypernetworks/experiment.py:33-46]()

## Conclusion

The recurrent network implementations in this repository provide a unified framework for working with different architectures:

| Architecture | Key Features | Best Use Cases |
|--------------|--------------|----------------|
| LSTM | Gating mechanisms, stable gradients | General sequence modeling |
| RHN | Highway connections, deep per-timestep processing | Complex temporal dependencies |
| HyperLSTM | Dynamic parameters via hypernetwork | Adaptive sequence modeling |

All implementations follow consistent patterns, making it easy to understand the differences between architectures and experiment with various configurations.

Sources: [labml_nn/lstm/__init__.py](), [labml_nn/recurrent_highway_networks/__init__.py](), [labml_nn/hypernetworks/hyper_lstm.py]()

---

